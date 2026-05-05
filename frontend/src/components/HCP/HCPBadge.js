import React from 'react';

const SPECIALTY_COLORS = {
  Cardiology: '#e8f0fe',
  Oncology: '#fce8e6',
  Neurology: '#e6f4ea',
  Endocrinology: '#fef7e0',
  Rheumatology: '#f3e8fd',
  Pulmonology: '#e8f5e9',
  Gastroenterology: '#fff3e0',
  Nephrology: '#e3f2fd',
  Hematology: '#fce4ec',
  Dermatology: '#f9fbe7',
  default: '#f1f3f4',
};

function HCPBadge({ name, specialty, institution }) {
  if (!name) return null;

  const initials = name
    .replace(/^Dr\.?\s*/i, '')
    .split(' ')
    .filter(Boolean)
    .slice(0, 2)
    .map((w) => w[0])
    .join('')
    .toUpperCase();

  const bgColor = SPECIALTY_COLORS[specialty] || SPECIALTY_COLORS.default;

  return (
    <div className="hcp-badge">
      <div className="hcp-badge__avatar" style={{ backgroundColor: bgColor }}>
        {initials}
      </div>
      <div className="hcp-badge__info">
        <div className="hcp-badge__name">{name}</div>
        {specialty && (
          <div className="hcp-badge__specialty">{specialty}</div>
        )}
        {institution && (
          <div className="hcp-badge__institution">{institution}</div>
        )}
      </div>
      <div className="hcp-badge__matched">
        <span className="hcp-badge__matched-icon">✓</span> Matched
      </div>
    </div>
  );
}

export default HCPBadge;
