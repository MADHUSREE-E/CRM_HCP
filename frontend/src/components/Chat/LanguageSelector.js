import React from 'react';
import { useDispatch, useSelector } from 'react-redux';
import { setDetectedLanguage } from '../../store/slices/chatSlice';
import '../../styles/LanguageSelector.css';

const LANGUAGES = [
  { code: 'en', name: 'English', flag: '🇬🇧' },
  { code: 'te', name: 'Telugu', flag: '🇮🇳' },
  { code: 'hi', name: 'Hindi', flag: '🇮🇳' },
];

export default function LanguageSelector() {
  const dispatch = useDispatch();
  const detectedLanguage = useSelector((state) => state.chat.detectedLanguage);
  const [isOpen, setIsOpen] = React.useState(false);

  const currentLang = LANGUAGES.find((l) => l.code === detectedLanguage) || LANGUAGES[0];

  const handleSelectLanguage = (code) => {
    dispatch(setDetectedLanguage(code));
    setIsOpen(false);
  };

  return (
    <div className="language-selector">
      <button
        className="language-selector-button"
        onClick={() => setIsOpen(!isOpen)}
        title="Select language for input"
      >
        <span className="language-flag">{currentLang.flag}</span>
        <span className="language-name">{currentLang.name}</span>
        <span className={`language-icon ${isOpen ? 'open' : ''}`}>▼</span>
      </button>

      {isOpen && (
        <div className="language-dropdown">
          <div className="language-dropdown-header">Choose Input Language</div>
          {LANGUAGES.map((lang) => (
            <button
              key={lang.code}
              className={`language-option ${lang.code === detectedLanguage ? 'selected' : ''}`}
              onClick={() => handleSelectLanguage(lang.code)}
            >
              <span className="option-flag">{lang.flag}</span>
              <span className="option-name">{lang.name}</span>
              {lang.code === detectedLanguage && <span className="checkmark">✓</span>}
            </button>
          ))}
          <div className="language-dropdown-footer">
            <small>✨ Auto-detection is enabled. Manually select to override.</small>
          </div>
        </div>
      )}
    </div>
  );
}
