// Crossword Puzzle Editor — the Files tab: files attached to the puzzle
//
// The server reads and writes the files; this only lists them and asks. Also
// home to the sync that opening, saving and closing a puzzle trigger.

import { registerActions } from '../core/actions.js';
import { apiFetch } from '../core/api.js';
import { escapeHtml } from '../core/dom.js';
import { AppState } from '../core/state.js';
import { askConfirm, askText } from '../ui/dialogs.js';
import { showMessageLine, showRequestError } from '../ui/message-line.js';
import { renderPuzzleEditorRhs } from './editor.js';

registerActions({
    'files-attach':     () => attachFile(),
    'files-sync':       () => syncNow(),
    'files-check-in':   (el) => checkIn(Number(el.dataset.id)),
    'files-check-out':  (el) => checkOut(Number(el.dataset.id)),
    'files-relink':     (el) => changePath(Number(el.dataset.id)),
    'files-remove':     (el) => removeAttachment(Number(el.dataset.id)),
    'files-versions':   (el) => toggleVersions(Number(el.dataset.id)),
    'files-restore':    (el) => restore(Number(el.dataset.id), Number(el.dataset.version)),
    'files-restore-to': (el) => restoreTo(Number(el.dataset.id), Number(el.dataset.version)),
});

const STATUS_LABELS = {
    stored: 'Stored',
    checked_out: 'Checked out',
    changed: 'Checked out, changed',
    unreadable: 'Cannot read file',
};

// The list for the puzzle called `name`, and the one attachment whose
// versions are showing
const panel = { name: null, items: null, openId: null, versions: [] };

export function forgetAttachments() {
    Object.assign(panel, { name: null, items: null, openId: null, versions: [] });
}

export function renderAttachmentsPanel() {
    const name = AppState.puzzleName;
    if (!name) {
        return '<div class="sidebar-empty">Save the puzzle before attaching files to it.</div>';
    }
    if (panel.name !== name) {
        Object.assign(panel, { name, items: null, openId: null, versions: [] });
        refresh();
    }
    if (panel.items === null) return '<div class="sidebar-empty">Loading files…</div>';
    const items = panel.items.length
        ? panel.items.map(renderItem).join('')
        : '<div class="sidebar-empty">No files attached.</div>';
    return `<div class="files-toolbar">
        <button class="btn btn-primary" data-action="files-attach">Attach file…</button>
        <button class="btn btn-secondary" data-action="files-sync">Sync now</button>
      </div>${items}`;
}

// Store any changed files. Resolves to what to report, and never rejects, so
// a problem here cannot stop an open, save or close.
export async function syncAttachments() {
    const name = AppState.puzzleName;

    // A new puzzle goes by an internal __new__ name until it is first saved
    if (!name || name.startsWith('__')) return null;
    try {
        const data = await apiFetch('POST', `${basePath(name)}/sync`);
        if (panel.name === name && data.results.length) await refresh();
        return data;
    } catch (e) { return { error: e }; }
}

// Say what a sync did, on the message line
export function reportAttachmentSync(sync, { onlyProblems = false } = {}) {
    if (!sync) return;
    if (sync.error) { showRequestError('Error syncing attached files', sync.error); return; }
    const named = (result) => sync.results
        .filter(r => r.result === result)
        .map(r => r.name)
        .join(', ');
    const unreadable = named('unreadable');
    const stored = named('stored');
    if (unreadable) {
        showMessageLine(`Could not read attached file: ${unreadable}`, 'error');
    } else if (stored && !onlyProblems) {
        showMessageLine(`Stored a new version of ${stored}.`, 'notice');
    }
}

function renderItem(item) {
    const onDisk = item.status === 'checked_out' || item.status === 'changed';
    const button = (action, label) =>
        `<button class="btn btn-secondary" data-action="${action}" data-id="${item.id}">${label}</button>`;
    return `<div class="files-item">
        <div class="files-heading">
          <b>${escapeHtml(item.name)}</b>
          <span class="files-status files-status-${item.status}"
                title="${escapeHtml(item.detail || `Last stored ${formatTime(item.stored_at)}`)}">${STATUS_LABELS[item.status]}</span>
        </div>
        <div class="files-path">${escapeHtml(item.path)}</div>
        ${item.status === 'stored' ? button('files-check-out', 'Check out') : ''}
        ${onDisk ? button('files-check-in', 'Check in') : ''}
        ${button('files-versions', 'Versions')}
        ${button('files-relink', 'Change path')}
        ${button('files-remove', 'Remove')}
        ${panel.openId === item.id ? renderVersions(item) : ''}
      </div>`;
}

function renderVersions(item) {
    const rows = panel.versions.map(v => {
        const data = `data-id="${item.id}" data-version="${v.id}"`;
        return `<li>
            <span>${formatTime(v.stored_at)}, ${v.size.toLocaleString()} bytes</span>
            <button class="btn btn-secondary" data-action="files-restore" ${data}>Restore</button>
            <button class="btn btn-secondary" data-action="files-restore-to" ${data}>Restore to…</button>
          </li>`;
    }).join('');
    return `<ul class="files-versions">${rows}</ul>`;
}

function formatTime(iso) {
    return new Date(iso).toLocaleString();
}

function basePath(name) {
    return `/api/puzzles/${encodeURIComponent(name)}/attachments`;
}

// Fetch the list (and open versions) again and redraw
async function refresh() {
    const name = panel.name;
    try {
        const { attachments } = await apiFetch('GET', basePath(name));
        let versions = [];
        const openId = attachments.some(a => a.id === panel.openId) ? panel.openId : null;
        if (openId !== null) {
            versions = (await apiFetch('GET', `${basePath(name)}/${openId}/versions`)).versions;
        }
        if (panel.name !== name) return;   // another puzzle by now
        Object.assign(panel, { items: attachments, openId, versions });
    } catch (e) {
        if (panel.name !== name) return;
        panel.items = [];
        showRequestError('Error listing attached files', e);
    }
    renderPuzzleEditorRhs();
}

// Send a change to the server, then redraw; errors go to the message line
async function change(method, suffix, body) {
    try {
        const data = await apiFetch(method, basePath(panel.name) + suffix, body);
        await refresh();
        return data;
    } catch (e) {
        showRequestError('Attachment error', e);
        return null;
    }
}

async function attachFile() {
    const path = await askText('Attach file', 'Path of the file (~ is your home folder):', '~/Desktop/');
    if (path === null) return;
    await change('POST', '', { path });
}

async function syncNow() {
    const sync = await syncAttachments();
    reportAttachmentSync(sync);
    const current = ['unchanged', 'checked_in'];
    if (sync && sync.results && sync.results.every(r => current.includes(r.result))) {
        showMessageLine('Attached files are up to date.', 'notice');
    }
}

async function checkIn(id) {
    const item = await change('POST', `/${id}/checkin`);
    if (item) showMessageLine(`Checked in ${item.name} and removed it from disk.`, 'notice');
}

async function checkOut(id) {
    await restore(id, null);
}

async function changePath(id) {
    const item = panel.items.find(a => a.id === id);
    const path = await askText('Change path', 'New path of the file:', item.path);
    if (path === null) return;
    await change('PUT', `/${id}/path`, { path });
}

async function removeAttachment(id) {
    const item = panel.items.find(a => a.id === id);
    const fate = item.status === 'stored'
        ? 'It is not on disk, so <b>this deletes the only copy</b>.'
        : 'The file on disk is not touched.';
    const confirmed = await askConfirm('Remove attachment',
        `Remove <b>${escapeHtml(item.name)}</b> and all its stored versions? ${fate}`);
    if (!confirmed) return;
    await change('DELETE', `/${id}`);
}

async function toggleVersions(id) {
    panel.openId = panel.openId === id ? null : id;
    panel.versions = [];
    await refresh();
}

async function restore(id, versionId, path = null) {
    const body = { version_id: versionId, path };
    let result = await change('POST', `/${id}/restore`, body);
    if (result && result.needs_confirm) {
        const warning = result.stored ? '' : ' Its current contents are <b>not</b> stored.';
        const confirmed = await askConfirm('Overwrite file',
            `Replace <b>${escapeHtml(result.path)}</b>?${warning}`, 'Overwrite');
        if (!confirmed) return;
        result = await change('POST', `/${id}/restore`, { ...body, overwrite: true });
    }
    if (result) showMessageLine(`Restored to ${result.path}.`, 'notice');
}

async function restoreTo(id, versionId) {
    const item = panel.items.find(a => a.id === id);
    const path = await askText('Restore to', 'Path to write the file to:', item.path);
    if (path === null) return;
    await restore(id, versionId, path);
}
