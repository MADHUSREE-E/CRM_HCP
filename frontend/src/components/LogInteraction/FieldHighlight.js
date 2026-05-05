import React, { useEffect, useState } from 'react';

function FieldHighlight({ isHighlighted, children }) {
  const [animating, setAnimating] = useState(false);

  useEffect(() => {
    if (isHighlighted) {
      setAnimating(true);
      const t = setTimeout(() => setAnimating(false), 1800);
      return () => clearTimeout(t);
    }
  }, [isHighlighted]);

  return (
    <div className={`field-highlight${animating ? ' field-highlight--active' : ''}`}>
      {children}
    </div>
  );
}

export default FieldHighlight;
