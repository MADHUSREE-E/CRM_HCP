import React, { useEffect } from 'react';
import { useSelector, useDispatch } from 'react-redux';
import FormField from './FormField';
import HCPBadge from '../HCP/HCPBadge';
import { clearHighlights } from '../../store/slices/interactionSlice';

const INTERACTION_TYPE_COLORS = {
  in_person: { bg: '#e8f5e9', color: '#2e7d32', label: 'In Person' },
  phone_call: { bg: '#e3f2fd', color: '#1565c0', label: 'Phone Call' },
  virtual_meeting: { bg: '#f3e5f5', color: '#6a1b9a', label: 'Virtual Meeting' },
  email: { bg: '#fff3e0', color: '#e65100', label: 'Email' },
  conference: { bg: '#fce4ec', color: '#880e4f', label: 'Conference' },
};

const SENTIMENT_STYLES = {
  positive: { bg: '#e8f5e9', color: '#2e7d32', dot: '#43a047', label: 'Positive' },
  neutral: { bg: '#f1f3f4', color: '#5f6368', dot: '#9aa0a6', label: 'Neutral' },
  negative: { bg: '#fce8e6', color: '#c62828', dot: '#e53935', label: 'Negative' },
};

function formatDate(dateStr, timeStr) {
  if (!dateStr) return null;
  try {
    const date = new Date(`${dateStr}T${timeStr || '00:00'}:00`);
    const opts = {
      year: 'numeric',
      month: 'long',
      day: 'numeric',
    };
    const formatted = date.toLocaleDateString('en-IN', opts);
    if (timeStr) {
      const timeOpts = { hour: '2-digit', minute: '2-digit', hour12: true };
      return `${formatted} at ${date.toLocaleTimeString('en-IN', timeOpts)}`;
    }
    return formatted;
  } catch {
    return dateStr;
  }
}

function InteractionForm() {
  const dispatch = useDispatch();
  const { formData, highlightedFields } = useSelector((s) => s.interaction);

  const isHL = (field) => highlightedFields.includes(field);

  useEffect(() => {
    if (highlightedFields.length > 0) {
      const t = setTimeout(() => dispatch(clearHighlights()), 2500);
      return () => clearTimeout(t);
    }
  }, [highlightedFields, dispatch]);

  const {
    hcp_name,
    hcp_specialty,
    interaction_type,
    interaction_date,
    interaction_time,
    location,
    attendees,
    topics_discussed,
    products_discussed,
    materials_shared,
    samples_distributed,
    ai_summary,
    sentiment,
    follow_up_actions,
    next_steps,
    objectives,
    notes,
  } = formData;

  const typeStyle = INTERACTION_TYPE_COLORS[interaction_type] || null;
  const sentimentStyle = SENTIMENT_STYLES[sentiment] || null;
  const formattedDate = formatDate(interaction_date, interaction_time);

  return (
    <div className="interaction-form">
      {/* Section Header */}
      <div className="form-section-header">
        <h2 className="form-section-title">Interaction Details</h2>
      </div>

      {/* HCP Name */}
      <FormField
        label="HCP Name"
        fieldName="hcp_name"
        isHighlighted={isHL('hcp_name') || isHL('hcp_specialty')}
        isEmpty={!hcp_name}
      >
        <HCPBadge name={hcp_name} specialty={hcp_specialty} />
      </FormField>

      {/* Interaction Type */}
      <FormField
        label="Interaction Type"
        fieldName="interaction_type"
        isHighlighted={isHL('interaction_type')}
        isEmpty={!interaction_type}
      >
        {typeStyle && (
          <span
            className="pill"
            style={{ backgroundColor: typeStyle.bg, color: typeStyle.color }}
          >
            {typeStyle.label}
          </span>
        )}
      </FormField>

      {/* Date & Time */}
      <FormField
        label="Date & Time"
        fieldName="interaction_date"
        isHighlighted={isHL('interaction_date') || isHL('interaction_time')}
        isEmpty={!interaction_date}
      >
        <span className="date-display">{formattedDate}</span>
      </FormField>

      {/* Location */}
      <FormField
        label="Location"
        fieldName="location"
        isHighlighted={isHL('location')}
        isEmpty={!location}
      >
        <span className="location-display">📍 {location}</span>
      </FormField>

      {/* Attendees */}
      <FormField
        label="Attendees"
        fieldName="attendees"
        isHighlighted={isHL('attendees')}
        isEmpty={!attendees || attendees.length === 0}
      >
        <div className="chip-list">
          {(attendees || []).map((a, i) => (
            <span key={i} className="chip">
              {a}
            </span>
          ))}
        </div>
      </FormField>

      {/* Products Discussed */}
      <FormField
        label="Products Discussed"
        fieldName="products_discussed"
        isHighlighted={isHL('products_discussed')}
        isEmpty={!products_discussed || products_discussed.length === 0}
      >
        <div className="chip-list">
          {(products_discussed || []).map((p, i) => (
            <span key={i} className="chip chip--product">
              {p}
            </span>
          ))}
        </div>
      </FormField>

      {/* Topics Discussed */}
      <FormField
        label="Topics Discussed"
        fieldName="topics_discussed"
        isHighlighted={isHL('topics_discussed')}
        isEmpty={!topics_discussed}
      >
        <p className="text-block">{topics_discussed}</p>
      </FormField>

      {/* Objectives */}
      <FormField
        label="Objectives"
        fieldName="objectives"
        isHighlighted={isHL('objectives')}
        isEmpty={!objectives}
      >
        <p className="text-block">{objectives}</p>
      </FormField>

      {/* Materials Shared */}
      <FormField
        label="Materials Shared"
        fieldName="materials_shared"
        isHighlighted={isHL('materials_shared')}
        isEmpty={!materials_shared || materials_shared.length === 0}
      >
        <ul className="resource-list">
          {(materials_shared || []).map((m, i) => (
            <li key={i} className="resource-list__item">
              <span className="resource-list__name">{m.name}</span>
              <span className="resource-list__qty">×{m.quantity}</span>
            </li>
          ))}
        </ul>
      </FormField>

      {/* Samples Distributed */}
      <FormField
        label="Samples Distributed"
        fieldName="samples_distributed"
        isHighlighted={isHL('samples_distributed')}
        isEmpty={!samples_distributed || samples_distributed.length === 0}
      >
        <ul className="resource-list">
          {(samples_distributed || []).map((s, i) => (
            <li key={i} className="resource-list__item">
              <span className="resource-list__name">{s.product}</span>
              <span className="resource-list__qty">×{s.quantity}</span>
            </li>
          ))}
        </ul>
      </FormField>

      {/* Notes */}
      <FormField
        label="Notes"
        fieldName="notes"
        isHighlighted={isHL('notes')}
        isEmpty={!notes}
      >
        <p className="text-block">{notes}</p>
      </FormField>

      {/* AI Summary */}
      <FormField
        label="AI Summary"
        fieldName="ai_summary"
        isHighlighted={isHL('ai_summary')}
        isEmpty={!ai_summary}
      >
        <div className="ai-summary-box">
          <span className="ai-summary-box__icon">🤖</span>
          <p>{ai_summary}</p>
        </div>
      </FormField>

      {/* Sentiment */}
      <FormField
        label="Sentiment"
        fieldName="sentiment"
        isHighlighted={isHL('sentiment')}
        isEmpty={!sentiment}
      >
        {sentimentStyle && (
          <span
            className="sentiment-badge"
            style={{ backgroundColor: sentimentStyle.bg, color: sentimentStyle.color }}
          >
            <span
              className="sentiment-badge__dot"
              style={{ backgroundColor: sentimentStyle.dot }}
            />
            {sentimentStyle.label}
          </span>
        )}
      </FormField>

      {/* Follow-up Actions */}
      <FormField
        label="Follow-up Actions"
        fieldName="follow_up_actions"
        isHighlighted={isHL('follow_up_actions')}
        isEmpty={!follow_up_actions || follow_up_actions.length === 0}
      >
        <ol className="followup-list">
          {(follow_up_actions || []).map((action, i) => (
            <li key={i} className="followup-list__item">
              {action}
            </li>
          ))}
        </ol>
      </FormField>

      {/* Next Steps */}
      <FormField
        label="Next Steps"
        fieldName="next_steps"
        isHighlighted={isHL('next_steps')}
        isEmpty={!next_steps}
      >
        <p className="text-block text-block--next-steps">{next_steps}</p>
      </FormField>
    </div>
  );
}

export default InteractionForm;
