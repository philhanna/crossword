// Crossword Puzzle Editor — the minimum word score autofill uses
//
// The configured min_word_score is the default. The user can override it for
// the rest of the session, from the Autofill menu or, when a fill fails
// because too few words qualify, from the prompt that follows the failure.
// The override is not saved anywhere.

import { ApiError } from '../core/api.js';
import { escapeHtml } from '../core/dom.js';
import { askText, showAlert } from '../ui/dialogs.js';

// The server adds this to a failure message when a minimum score is in force
const HINT = 'A lower minimum score may help.';

// How far below the score in force the retry prompt starts
const RETRY_STEP = 10;

// defaultScore: the configured minimum, 0 for none. override: the number the
// user chose, or null to use the default.
const score = { defaultScore: 0, override: null };

export function setDefaultMinScore(value) {
    const n = Number(value);
    score.defaultScore = Number.isFinite(n) && n > 0 ? n : 0;
}

// The Autofill menu's label for the setting, showing what is in force
export function minScoreMenuLabel() {
    const dflt = score.defaultScore || 'none';
    if (score.override === null) return `Minimum score\u2026 (${dflt})`;
    return `Minimum score\u2026 (${score.override}, default ${dflt})`;
}

// Ask for a new override. Blank goes back to the default. Cancel changes nothing.
export async function askMinScore() {
    const label = '<b>Lowest word score to use:</b><br>'
        + 'Words scored below it are left out of the fill; unscored words are always used. '
        + '0 uses every word. Leave blank for the default '
        + `(${score.defaultScore || 'none'}).`;
    const text = await askText('Autofill minimum score', label,
                               score.override === null ? '' : String(score.override),
                               { required: false });
    if (text === null) return;
    setOverrideFromText(text);
}

// Run send(body) with the score override in its request body. If the fill
// fails for want of words, offer to retry with a lower minimum, and go on
// until it works, the user cancels, or the failure is of another kind.
export async function autofillWithRetry(send, extraBody = {}) {
    for (;;) {
        const body = { ...extraBody };
        if (score.override !== null) body.min_score = score.override;
        try {
            return await send(body);
        } catch (e) {
            if (!(e instanceof ApiError) || !e.message.includes(HINT)) throw e;
            if (!await askRetryScore(e.message)) throw e;
        }
    }
}

async function askRetryScore(message) {
    const inForce = score.override ?? score.defaultScore;
    const label = `${escapeHtml(message)}<br><br><b>Retry with minimum score:</b>`;
    const text = await askText('Autofill failed', label,
                               String(Math.max(0, inForce - RETRY_STEP)), { required: true });
    return text !== null && setOverrideFromText(text);
}

// True if text was a valid score (or blank) and is now in force
function setOverrideFromText(text) {
    const trimmed = text.trim();
    if (trimmed === '') {
        score.override = null;
        return true;
    }
    const n = Number(trimmed);
    if (!Number.isFinite(n) || n < 0) {
        showAlert('Autofill minimum score', 'The minimum score must be a number, 0 or more.');
        return false;
    }
    score.override = n;
    return true;
}
