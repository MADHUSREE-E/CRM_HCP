import React, { useState, useRef } from 'react';
import '../../styles/VoiceInput.css';

const VoiceInput = ({ onVoiceInput }) => {
  const [isListening, setIsListening] = useState(false);
  const [transcript, setTranscript] = useState('');
  const recognitionRef = useRef(null);

  // Initialize Web Speech API
  const initializeSpeechRecognition = () => {
    if (!recognitionRef.current) {
      const SpeechRecognition =
        window.SpeechRecognition || window.webkitSpeechRecognition;

      if (!SpeechRecognition) {
        alert('Speech Recognition API not supported in this browser');
        return false;
      }

      const recognition = new SpeechRecognition();
      recognition.continuous = false;
      recognition.interimResults = true;
      recognition.lang = 'en-US'; // Will change based on selected language

      recognition.onstart = () => {
        setIsListening(true);
        setTranscript('');
      };

      recognition.onresult = (event) => {
        let interimTranscript = '';

        for (let i = event.resultIndex; i < event.results.length; i++) {
          const transcript = event.results[i][0].transcript;

          if (event.results[i].isFinal) {
            setTranscript((prev) => prev + transcript + ' ');
          } else {
            interimTranscript += transcript;
          }
        }

        if (interimTranscript) {
          setTranscript((prev) => {
            const parts = prev.split('|');
            return parts[0] + '| ' + interimTranscript;
          });
        }
      };

      recognition.onerror = (event) => {
        console.error('Speech recognition error:', event.error);
        alert(`Speech recognition error: ${event.error}`);
      };

      recognition.onend = () => {
        setIsListening(false);
      };

      recognitionRef.current = recognition;
    }

    return true;
  };

  const startListening = () => {
    if (initializeSpeechRecognition()) {
      recognitionRef.current.start();
    }
  };

  const stopListening = () => {
    if (recognitionRef.current) {
      recognitionRef.current.stop();
    }
  };

  const handleSend = () => {
    if (transcript.trim()) {
      const finalText = transcript.replace('|', '').trim();
      onVoiceInput(finalText);
      setTranscript('');
    }
  };

  const handleClear = () => {
    setTranscript('');
    if (isListening) {
      stopListening();
    }
  };

  return (
    <div className="voice-input-container">
      <div className="voice-input-controls">
        <button
          className={`voice-btn ${isListening ? 'listening' : ''}`}
          onClick={isListening ? stopListening : startListening}
          title={isListening ? 'Stop listening' : 'Start voice input'}
        >
          🎤 {isListening ? 'Listening...' : 'Voice Input'}
        </button>

        {transcript && (
          <>
            <button className="voice-btn send-btn" onClick={handleSend}>
              ✓ Send
            </button>
            <button className="voice-btn clear-btn" onClick={handleClear}>
              ✕ Clear
            </button>
          </>
        )}
      </div>

      {transcript && (
        <div className="voice-transcript">
          <strong>Recognized:</strong> {transcript.replace('|', '')}
        </div>
      )}
    </div>
  );
};

export default VoiceInput;
