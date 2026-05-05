import React, { useEffect, useRef, useState, useCallback } from 'react';
import { useDispatch, useSelector } from 'react-redux';
import {
  fetchInteractionsListThunk,
  loadInteractionThunk,
  deleteInteractionThunk,
} from '../../store/slices/interactionSlice';

const SENTIMENT_DOTS = {
  positive: '#43a047',
  neutral: '#9aa0a6',
  negative: '#e53935',
};

const TYPE_LABELS = {
  in_person: 'In Person',
  phone_call: 'Phone Call',
  virtual_meeting: 'Virtual',
  email: 'Email',
  conference: 'Conference',
};

function formatDateShort(iso) {
  if (!iso) return '—';
  try {
    const d = new Date(iso);
    return d.toLocaleDateString('en-IN', {
      month: 'short',
      day: 'numeric',
      year: 'numeric',
    });
  } catch {
    return iso.slice(0, 10);
  }
}

function InteractionsDropdown() {
  const dispatch = useDispatch();
  const { savedList, listStatus, savedInteractionId } = useSelector(
    (s) => s.interaction
  );
  const [open, setOpen] = useState(false);
  const wrapperRef = useRef(null);

  const refresh = useCallback(() => {
    dispatch(fetchInteractionsListThunk());
  }, [dispatch]);

  // Refresh on mount so the count badge is accurate immediately
  useEffect(() => {
    refresh();
  }, [refresh]);

  // Refresh again whenever the panel opens (in case a save happened elsewhere)
  useEffect(() => {
    if (open) refresh();
  }, [open, refresh]);

  // Close when clicking outside
  useEffect(() => {
    const onMouseDown = (e) => {
      if (wrapperRef.current && !wrapperRef.current.contains(e.target)) {
        setOpen(false);
      }
    };
    document.addEventListener('mousedown', onMouseDown);
    return () => document.removeEventListener('mousedown', onMouseDown);
  }, []);

  const handleSelect = (id) => {
    dispatch(loadInteractionThunk(id));
    setOpen(false);
  };

  const handleDelete = (e, item) => {
    // Stop the click from also triggering handleSelect on the row
    e.stopPropagation();
    e.preventDefault();
    const hcpName = item.hcp?.name || `interaction #${item.id}`;
    const ok = window.confirm(
      `Delete the saved interaction with ${hcpName}?\n\nThis cannot be undone.`
    );
    if (!ok) return;
    dispatch(deleteInteractionThunk(item.id));
  };

  return (
    <div className="saved-dropdown" ref={wrapperRef}>
      <button
        className="saved-dropdown__trigger"
        onClick={() => setOpen(!open)}
        title="View previously saved interactions"
      >
        <span className="saved-dropdown__icon">📂</span>
        <span>Past</span>
        <span className="saved-dropdown__count">{savedList.length}</span>
      </button>

      {open && (
        <div className="saved-dropdown__panel">
          <div className="saved-dropdown__panel-header">
            <span>Saved Interactions</span>
            <button
              className="saved-dropdown__refresh"
              onClick={refresh}
              title="Refresh list"
            >
              ↻
            </button>
          </div>

          <div className="saved-dropdown__panel-body">
            {listStatus === 'loading' && (
              <div className="saved-dropdown__placeholder">Loading…</div>
            )}
            {listStatus === 'error' && (
              <div className="saved-dropdown__placeholder saved-dropdown__placeholder--error">
                Could not load list. Is the backend running?
              </div>
            )}
            {listStatus !== 'loading' && savedList.length === 0 && (
              <div className="saved-dropdown__placeholder">
                No saved interactions yet.<br />
                Describe a meeting and click <em>Save Interaction</em>.
              </div>
            )}

            {savedList.map((item) => {
              // Prefer the snapshot saved on the interaction itself, so name
              // edits made via chat are reflected here even if hcp_id wasn't
              // re-matched (e.g. user typed a name not in the HCP table).
              const hcpName = item.hcp_name || item.hcp?.name || 'Unknown HCP';
              const initials = hcpName
                .replace(/^Dr\.?\s*/i, '')
                .split(' ')
                .filter(Boolean)
                .slice(0, 2)
                .map((w) => w[0])
                .join('')
                .toUpperCase();
              const isCurrent = savedInteractionId === item.id;
              const sentimentColor =
                SENTIMENT_DOTS[item.sentiment] || SENTIMENT_DOTS.neutral;

              return (
                <div
                  key={item.id}
                  className={`saved-dropdown__item${isCurrent ? ' saved-dropdown__item--current' : ''}`}
                  role="button"
                  tabIndex={0}
                  onClick={() => handleSelect(item.id)}
                  onKeyDown={(e) => {
                    if (e.key === 'Enter' || e.key === ' ') {
                      e.preventDefault();
                      handleSelect(item.id);
                    }
                  }}
                >
                  <div className="saved-dropdown__avatar">{initials || '?'}</div>
                  <div className="saved-dropdown__item-body">
                    <div className="saved-dropdown__item-name">
                      {hcpName}
                      {item.hcp?.specialty && (
                        <span className="saved-dropdown__item-specialty">
                          {' · '}
                          {item.hcp.specialty}
                        </span>
                      )}
                    </div>
                    <div className="saved-dropdown__item-meta">
                      <span>{formatDateShort(item.interaction_date || item.created_at)}</span>
                      {item.interaction_type && (
                        <>
                          <span className="saved-dropdown__sep">•</span>
                          <span>{TYPE_LABELS[item.interaction_type] || item.interaction_type}</span>
                        </>
                      )}
                      {item.location && (
                        <>
                          <span className="saved-dropdown__sep">•</span>
                          <span className="saved-dropdown__location">{item.location}</span>
                        </>
                      )}
                    </div>
                  </div>
                  <div
                    className="saved-dropdown__sentiment-dot"
                    style={{ backgroundColor: sentimentColor }}
                    title={`Sentiment: ${item.sentiment || 'neutral'}`}
                  />
                  <button
                    type="button"
                    className="saved-dropdown__delete"
                    onClick={(e) => handleDelete(e, item)}
                    title="Delete this interaction"
                    aria-label={`Delete interaction with ${hcpName}`}
                  >
                    🗑
                  </button>
                </div>
              );
            })}
          </div>
        </div>
      )}
    </div>
  );
}

export default InteractionsDropdown;
