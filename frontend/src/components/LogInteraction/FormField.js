import React from 'react';
import FieldHighlight from './FieldHighlight';

function FormField({ label, fieldName, isHighlighted, isEmpty, children }) {
  return (
    <div className={`form-field${isEmpty ? ' form-field--empty' : ''}`}>
      <div className="form-field__header">
        <label className="form-field__label">{label}</label>
        {isHighlighted && (
          <span className="form-field__ai-badge">✓ AI filled</span>
        )}
      </div>
      <FieldHighlight isHighlighted={isHighlighted}>
        <div className="form-field__value">
          {isEmpty ? (
            <span className="form-field__placeholder">—</span>
          ) : (
            children
          )}
        </div>
      </FieldHighlight>
    </div>
  );
}

export default FormField;
