import React, { useEffect, useCallback } from 'react';
import { useDispatch, useSelector } from 'react-redux';
import InteractionForm from './InteractionForm';
import ChatPanel from '../Chat/ChatPanel';
import InteractionsDropdown from '../SavedInteractions/InteractionsDropdown';
import {
  saveInteractionThunk,
  resetSaveStatus,
  resetForm,
  fetchInteractionsListThunk,
} from '../../store/slices/interactionSlice';
import { resetChat } from '../../store/slices/chatSlice';
import '../../styles/LogInteraction.css';
import '../../styles/SavedInteractions.css';

function LogInteractionPage() {
  const dispatch = useDispatch();
  const { saveStatus, savedInteractionId, savedList, isDirty, formData } = useSelector(
    (s) => s.interaction
  );

  const hasContent = Boolean(
    formData.hcp_name ||
      formData.topics_discussed ||
      formData.products_discussed?.length
  );

  // Show a friendly position number (1 of N) instead of the raw database ID,
  // since Postgres auto-increment IDs don't recycle after deletes.
  const positionLabel = (() => {
    if (!savedInteractionId || savedList.length === 0) return null;
    const sorted = [...savedList].sort((a, b) => {
      const ad = new Date(a.created_at || 0).getTime();
      const bd = new Date(b.created_at || 0).getTime();
      return ad - bd; // oldest first → newest gets the highest number
    });
    const idx = sorted.findIndex((r) => r.id === savedInteractionId);
    if (idx === -1) return null;
    return `Record ${idx + 1} of ${sorted.length}`;
  })();

  const handleSave = useCallback(() => {
    if (!hasContent) return;
    dispatch(saveInteractionThunk());
  }, [dispatch, hasContent]);

  const handleNewInteraction = useCallback(() => {
    dispatch(resetForm());
    dispatch(resetChat());
  }, [dispatch]);

  useEffect(() => {
    if (saveStatus === 'saved') {
      // Refresh the saved-interactions list so a fresh save appears immediately
      dispatch(fetchInteractionsListThunk());
      const t = setTimeout(() => dispatch(resetSaveStatus()), 3000);
      return () => clearTimeout(t);
    }
  }, [saveStatus, dispatch]);

  const saveBtnLabel = {
    idle: 'Save Interaction',
    saving: 'Saving…',
    saved: '✓ Saved!',
    error: 'Retry Save',
  }[saveStatus];

  const saveBtnClass = `save-btn save-btn--${saveStatus}`;

  return (
    <div className="app-shell">
      <header className="app-header">
        <div className="app-header__left">
          <div className="app-header__logo">
            <span className="app-header__logo-icon">💊</span>
            <span className="app-header__logo-text">HCP CRM</span>
          </div>
          <h1 className="app-header__title">Log HCP Interaction</h1>
        </div>
        <div className="app-header__actions">
          {positionLabel && (
            <span className="saved-badge" title="Position in your saved list">
              {positionLabel}
            </span>
          )}
          {isDirty && hasContent && (
            <span
              className="saved-badge saved-badge--dirty"
              title="The form has changes that haven't been saved yet"
            >
              ● Unsaved changes
            </span>
          )}
          <InteractionsDropdown />
          <button
            className="new-btn"
            onClick={handleNewInteraction}
            title="Clear the form and start a fresh interaction"
          >
            + New
          </button>
          <button
            className={saveBtnClass}
            onClick={handleSave}
            disabled={saveStatus === 'saving' || !hasContent}
          >
            {saveBtnLabel}
          </button>
        </div>
      </header>

      <div className="split-screen">
        <div className="panel panel--left">
          <div className="panel__header">
            <span className="panel__header-icon">📋</span>
            <span className="panel__header-title">Interaction Record</span>
            <span className="panel__header-subtitle">Auto-filled by AI</span>
          </div>
          <div className="panel__body">
            <InteractionForm />
          </div>
        </div>

        <div className="panel-divider" />

        <div className="panel panel--right">
          <ChatPanel />
        </div>
      </div>
    </div>
  );
}

export default LogInteractionPage;
