// Crossword Puzzle Editor — autofilling a selected area
//
// A mode the user chooses from the Autofill menu. While it is on, dragging on
// the grid picks a rectangle, and Fill asks the server to fill the words that
// have a blank square inside it. Those words may run outside the rectangle, so
// the squares they will fill there are shaded too. Try again swaps in a
// different fill. Any other action leaves the mode first.

import { registerActions } from '../core/actions.js';
import { apiFetch } from '../core/api.js';
import { AppState } from '../core/state.js';
import { clearMessageLine, showMessageLine, showRequestError } from '../ui/message-line.js';
import { autofillWithRetry } from './autofill-score.js';
import { BOXSIZE } from '../svg/grid-svg.js';
import { renderPuzzleEditor } from './editor.js';
import {
    _normalizeWordText, clearSelection,
    completeSelectedWordEdit,
} from './selection.js';
import { stopPermute } from './word-drag.js';

const SVG_NS = 'http://www.w3.org/2000/svg';

const AREA_SHADE = 'rgba(70,130,220,0.35)';
const SPILL_SHADE = 'rgba(70,130,220,0.15)';

// Clicks on these keep the mode on; a click on any other control ends it. The
// dialogs are here for the prompt that follows a failed fill.
const OWN_CONTROLS = '#puzzle-svg, #puzzle-area-fill-btn, #puzzle-area-done-btn, #ib, #mb';
const CONTROLS = '[data-action], button, a, .app-menu-item';

// on: whether the mode is on. rect: the chosen rectangle as {top, left,
// bottom, right}, counting from one, or null. spill: the squares outside it
// that will be filled too, as [r, c] pairs. filled: whether the rectangle has
// been filled. busy: a request is under way. drag: the drag under way, holding
// where it began and what to restore if it is cancelled.
const area = { on: false, rect: null, spill: [], filled: false, busy: false, drag: null };

registerActions({
    'area-fill': () => fillArea(),
    'area-done': () => leaveAreaFill(),
});

export function isAreaFillOn() {
    return area.on;
}

// What the toolbar buttons should say and whether Fill can be pressed
export function areaFillButtons() {
    return {
        fill: area.filled ? 'Try again' : 'Fill',
        done: area.filled ? 'Done' : 'Cancel',
        canFill: !!area.rect && !area.busy,
    };
}

// ---------------------------------------------------------------------------
// Turning the mode on and off
// ---------------------------------------------------------------------------

export async function startAreaFill() {
    if (area.on) return;
    const result = await completeSelectedWordEdit({ keepSelection: false });
    if (result.error) return;
    clearSelection();
    stopPermute();
    Object.assign(area, { on: true, rect: null, spill: [], filled: false });
    document.addEventListener('keydown', onKeydown);
    document.addEventListener('click', onOtherClick, true);
    renderPuzzleEditor();
    showMessageLine('Drag over the area to fill. Esc to cancel.', 'notice', 0);
}

// Turn the mode off without redrawing; the caller redraws if it needs to.
export function stopAreaFill() {
    if (!area.on) return;
    area.on = false;
    endDrag();
    document.removeEventListener('keydown', onKeydown);
    document.removeEventListener('click', onOtherClick, true);
    clearMessageLine();
}

function leaveAreaFill() {
    stopAreaFill();
    renderPuzzleEditor();
}

function onKeydown(e) {
    if (e.key !== 'Escape' || area.busy) return;
    e.preventDefault();
    if (area.drag) {
        const { previous } = area.drag;
        endDrag();
        Object.assign(area, previous);
        renderPuzzleEditor();
        return;
    }
    leaveAreaFill();
}

// Runs before the clicked control's own action, so that it finds the mode off.
// While a fill is under way, other controls are ignored instead.
function onOtherClick(e) {
    if (!(e.target instanceof Element)) return;
    if (e.target.closest(OWN_CONTROLS) || !e.target.closest(CONTROLS)) return;
    if (area.busy) {
        e.preventDefault();
        e.stopPropagation();
        return;
    }
    leaveAreaFill();
}

// ---------------------------------------------------------------------------
// Dragging out the rectangle
// ---------------------------------------------------------------------------

// Called each time the grid is drawn while the mode is on
export function attachAreaDrag(svg) {
    svg.style.touchAction = 'none';
    svg.style.cursor = 'crosshair';
    svg.addEventListener('pointerdown', onPointerDown);
    drawShading(svg);
}

function onPointerDown(event) {
    if (event.button !== 0 || area.busy) return;
    const svg = event.currentTarget;
    const start = cellAt(svg, event);
    svg.setPointerCapture(event.pointerId);
    svg.addEventListener('pointermove', onPointerMove);
    svg.addEventListener('pointerup', onPointerUp);
    svg.addEventListener('pointercancel', onPointerUp);
    area.drag = {
        svg, start,
        previous: { rect: area.rect, spill: area.spill, filled: area.filled },
    };
    area.filled = false;
    chooseRect(start, start);
}

function onPointerMove(event) {
    if (!area.drag) return;
    chooseRect(area.drag.start, cellAt(area.drag.svg, event));
}

function onPointerUp() {
    if (!area.drag) return;
    endDrag();
    renderPuzzleEditor();
}

function endDrag() {
    const drag = area.drag;
    if (!drag) return;
    drag.svg.removeEventListener('pointermove', onPointerMove);
    drag.svg.removeEventListener('pointerup', onPointerUp);
    drag.svg.removeEventListener('pointercancel', onPointerUp);
    area.drag = null;
}

// The square under the pointer, or the nearest one if it is off the grid
function cellAt(svg, event) {
    const rect = svg.getBoundingClientRect();
    const n = AppState.puzzleData.grid.size;
    const within = v => Math.min(n, Math.max(1, Math.floor(1 + v / BOXSIZE)));
    return { r: within(event.clientY - rect.top), c: within(event.clientX - rect.left) };
}

// Make the rectangle with these two squares as opposite corners
function chooseRect(a, b) {
    area.rect = {
        top: Math.min(a.r, b.r), left: Math.min(a.c, b.c),
        bottom: Math.max(a.r, b.r), right: Math.max(a.c, b.c),
    };
    area.spill = spillSquares(area.rect);
    drawShading(area.drag.svg);
}

function contains(rect, r, c) {
    return r >= rect.top && r <= rect.bottom && c >= rect.left && c <= rect.right;
}

// The blank squares outside the rectangle that would be filled along with it.
// This repeats the server's rule for choosing words, to show it in advance.
function spillSquares(rect) {
    const squares = new Map();
    for (const word of AppState.puzzleData.puzzle.words) {
        const text = _normalizeWordText(word.answer, word.cells.length);
        const blanks = word.cells.filter((cell, i) => text[i] === ' ');
        if (!blanks.some(([r, c]) => contains(rect, r, c))) continue;
        for (const [r, c] of blanks) {
            if (!contains(rect, r, c)) squares.set(`${r},${c}`, [r, c]);
        }
    }
    return [...squares.values()];
}

// ---------------------------------------------------------------------------
// Shading
// ---------------------------------------------------------------------------

function drawShading(svg) {
    const old = svg.querySelector('#area-layer');
    if (old) old.remove();
    const { rect, spill } = area;
    if (!rect) return;
    const layer = document.createElementNS(SVG_NS, 'g');
    layer.id = 'area-layer';
    layer.setAttribute('pointer-events', 'none');
    for (let r = rect.top; r <= rect.bottom; r++) {
        for (let c = rect.left; c <= rect.right; c++) {
            addSquare(layer, r, c, 'area-cell', AREA_SHADE);
        }
    }
    for (const [r, c] of spill) addSquare(layer, r, c, 'area-spill', SPILL_SHADE);
    svg.appendChild(layer);
}

function addSquare(layer, r, c, className, fill) {
    const square = document.createElementNS(SVG_NS, 'rect');
    square.setAttribute('class', className);
    square.setAttribute('x', (c - 1) * BOXSIZE);
    square.setAttribute('y', (r - 1) * BOXSIZE);
    square.setAttribute('width', BOXSIZE);
    square.setAttribute('height', BOXSIZE);
    square.setAttribute('fill', fill);
    layer.appendChild(square);
}

// ---------------------------------------------------------------------------
// Filling
// ---------------------------------------------------------------------------

async function fillArea() {
    if (!area.rect || area.busy) return;
    const retry = area.filled;
    area.busy = true;
    renderPuzzleEditor();
    showMessageLine('Autofilling…', 'notice', 0);
    const base = `/api/puzzles/${encodeURIComponent(AppState.puzzleWorkingName)}`;
    try {
        // The area has no blanks left, so take the last fill out first
        if (retry) AppState.puzzleData = await apiFetch('POST', `${base}/undo`);
        try {
            AppState.puzzleData = await autofillWithRetry(
                body => apiFetch('POST', `${base}/autofill`, body), { area: area.rect });
        } catch (e) {
            if (retry) AppState.puzzleData = await apiFetch('POST', `${base}/redo`);
            throw e;
        }
        area.filled = true;
        showMessageLine('Area filled. Try again for a different fill, or Done to keep it.',
            'notice', 0);
    } catch (e) {
        showRequestError('Autofill failed', e);
    }
    area.busy = false;
    renderPuzzleEditor();
}
