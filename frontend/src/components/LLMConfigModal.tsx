// LLMConfigModal.tsx
import { useState, useEffect } from 'react';
import { useLLMConfig } from '../context/LLMConfigContext';
import PulseLoader from 'react-spinners/PulseLoader';

interface LLMConfigModalProps {
  isOpen: boolean;
  onClose: () => void;
}

const LLMConfigModal = ({ 
  isOpen, 
  onClose,
}: LLMConfigModalProps) => {
  const { config, setLLMConfig, llmData, loading, error } = useLLMConfig();
  const [selectedProvider, setSelectedProvider] = useState(config.provider);
  const [selectedModel, setSelectedModel] = useState(config.model);
  const [isConversational, setIsConversational] = useState(config.is_conversational);

  // Load config from localStorage on mount
  useEffect(() => {
    // Reset to current config values when modal mounts
    setSelectedProvider(config.provider);
    setSelectedModel(config.model);
    setIsConversational(config.is_conversational);
    console.log('Current LLM configuration on mount (from prior session if available):', config);
  }, []);

  // Initialize/update dropdowns (match config if possible), default to first available
  useEffect(() => {
    if (selectedProvider && llmData.length > 0) {
      const provider = llmData.find(p => p.name === selectedProvider);
      if (provider && provider.models.includes(config.model)) {
        setSelectedModel(config.model);
      } else if (provider && provider.models.length > 0) {
        // Otherwise, fall back to the first available model
        setSelectedModel(provider.models[0]);
      }
    } else if (!selectedProvider && llmData.length > 0) {
      setSelectedProvider(llmData[0].name);
      setSelectedModel(llmData[0].models[0] || '');
    }
  }, [selectedProvider, llmData]);

  // Handle save action
  const handleSave = () => {
    console.log('Saving config...');
    const newConfig = {
      provider: selectedProvider,
      model: selectedModel,
      is_conversational: isConversational
    };
    setLLMConfig(newConfig);
    console.log('Updated LLM configuration: ', newConfig)
    onClose();
  };

  // Reset state when modal closes without saving
  useEffect(() => {
    if (!isOpen && config) {
      setSelectedProvider(config.provider);
      setSelectedModel(config.model);
      setIsConversational(config.is_conversational);
    }
  }, [isOpen]);

  if (!isOpen) return null;

  return (
    <div className="modal-overlay" onClick={onClose}>
      <div className="modal-content" onClick={(e) => e.stopPropagation()}>
        <div className="modal-header">
          <h2>LLM Configuration</h2>
          <button className="close-button" onClick={onClose}>×</button>
        </div>
        
        <div className="modal-body">
          {loading ? (
            <PulseLoader 
                color="#3a78f3"
                loading={true}
                size={15}
                aria-label="loading-indicator"
            />
          ) : error ? (
            <div className="error">{error}</div>
          ) : (
            <>
              <div className="config-section">
                <label htmlFor="provider">Provider</label>
                <select 
                  id="provider"
                  value={selectedProvider}
                  onChange={(e) => setSelectedProvider(e.target.value)}
                  disabled={loading}
                >
                  {!loading && llmData.map(provider => (
                    <option key={provider.name} value={provider.name}>
                      {provider.name} {provider.available ? '(Available)' : '(Unavailable)'}
                    </option>
                  ))}
                </select>
              </div>

              <div className="config-section">
                <label htmlFor="model">Model</label>
                <select 
                  id="model"
                  value={selectedModel}
                  onChange={(e) => setSelectedModel(e.target.value)}
                  disabled={!selectedProvider}
                >
                  {!loading && selectedProvider && llmData
                    .find(p => p.name === selectedProvider)
                    ?.models.map(model => (
                      <option key={model} value={model}>{model}</option>
                    ))}
                </select>
              </div>

              <div className="config-section">
                <label className="checkbox-label">
                  <input
                    type="checkbox"
                    checked={isConversational}
                    onChange={(e) => setIsConversational(e.target.checked)}
                  />
                  Provide Reasoning
                </label>
              </div>
            </>
          )}
        </div>

        <div className="modal-footer">
          <button className="cancel-button" onClick={onClose}>Cancel</button>
          <button 
            className="save-button" 
            onClick={handleSave}
            disabled={loading || !selectedProvider || !selectedModel}
          >
            Save
          </button>
        </div>
      </div>
    </div>
  );
};

export default LLMConfigModal;
