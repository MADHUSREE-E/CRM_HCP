import React from 'react';
import '../../styles/LanguageIndicator.css';

const LANGUAGE_NAMES = {
  en: '🇬🇧 English',
  te: '🇮🇳 Telugu',
  hi: '🇮🇳 Hindi',
};

const LANGUAGE_COLORS = {
  en: '#007bff',
  te: '#28a745',
  hi: '#dc3545',
};

export default function LanguageIndicator({ languageInfo, isVisible = true }) {
  if (!isVisible || !languageInfo) {
    return null;
  }

  const { detected_language, language_name, confidence, is_translated } = languageInfo;
  const displayName = LANGUAGE_NAMES[detected_language] || language_name || detected_language;
  const color = LANGUAGE_COLORS[detected_language] || '#6c757d';
  const confidencePercent = Math.round(confidence * 100);

  return (
    <div className="language-indicator" style={{ borderLeftColor: color }}>
      <div className="language-badge" style={{ backgroundColor: color }}>
        {displayName}
      </div>
      <div className="language-details">
        <span className="confidence-text">Confidence: {confidencePercent}%</span>
        {is_translated && <span className="translated-badge">Auto-translated to English</span>}
      </div>
    </div>
  );
}
