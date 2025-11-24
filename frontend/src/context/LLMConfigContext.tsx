import { createContext, useContext, useEffect, useState } from 'react';
import type { ReactNode } from 'react';
import type { LLMConfig } from '../services/llmConfigService';
import { getCurrentLLMConfig, saveLLMConfig, fetchLLMData } from '../services/llmConfigService';

interface LLMConfigContextValue {
  config: LLMConfig;
  setLLMConfig: (config: LLMConfig) => void;
  llmData: { name: string; available: boolean; models: string[] }[];
  loading: boolean;
  error: string | null;
  isBlocked: boolean; // Prevent config changes during active LLM interaction
  setIsBlocked: (isBlocked: boolean) => void;
}

const LLMConfigContext = createContext<LLMConfigContextValue | undefined>(undefined);

export const useLLMConfig = (): LLMConfigContextValue => {
  const context = useContext(LLMConfigContext);
  if (!context) {
    throw new Error('useLLMConfig must be used within a LLMConfigProvider');
  }
  return context;
};

export const LLMConfigProvider = ({ children }: { children: ReactNode }) => {
  const [config, setConfigState] = useState<LLMConfig>(() => getCurrentLLMConfig());
  const [llmData, setLLMData] = useState<{ name: string; available: boolean; models: string[] }[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [isBlocked, setIsBlocked] = useState(false);

  // Fetch available LLM API data
  useEffect(() => {
    const fetchInitialData = async () => {
      try {
        console.log('Fetching available LLM data...');
        setLoading(true);
        const data = await fetchLLMData();
        setLLMData(data);
        console.log('Fetched available LLM data successfully');
        // Remove any duplicate models (by name) within each provider
        const uniqueData = data.map(provider => ({
          ...provider,
          models: Array.from(new Set(provider.models))
        }));
        setLLMData(uniqueData);
      } catch (err) {
        setError('Failed to fetch LLM data. Please try again.');
        console.error('Error fetching LLM data:', err);
      } finally {
        setLoading(false);
      }
    };

    fetchInitialData();
  }, []);
  
  // Persist to localStorage whenever it changes
  const setLLMConfig = (newConfig: LLMConfig) => {
    setConfigState(newConfig);
    saveLLMConfig(newConfig);
  };

  const value: LLMConfigContextValue = {
    config,
    setLLMConfig,
    llmData,
    loading,
    error,
    isBlocked,
    setIsBlocked
  };

  return (
    <LLMConfigContext.Provider value={value}>
      {children}
    </LLMConfigContext.Provider>
  );
};