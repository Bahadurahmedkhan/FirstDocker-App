/**
 * Enhanced Home page with enterprise-grade features and components.
 */
import React, { useState, useEffect } from 'react';
import Head from 'next/head';
import { useMotivation } from '../src/hooks/useMotivation';
import { useLocalStorage } from '../src/hooks/useLocalStorage';
import { isValidName } from '../src/lib/utils';
import Button from '../src/components/ui/Button';
import Input from '../src/components/ui/Input';
import Card from '../src/components/ui/Card';
import Alert from '../src/components/ui/Alert';
import type { MotivationalResponse } from '../src/types/api';

export default function Home() {
  // Custom hooks
  const {
    currentMessage,
    history,
    loading,
    error,
    getMotivation,
    getAdvancedMotivation,
    getRandomQuote,
    clearError,
    loadCategories,
    preferences,
    updatePreferences,
  } = useMotivation({ autoSave: true, maxHistory: 20 });

  const [name, setName] = useLocalStorage('userName', '');
  const [showAdvanced, setShowAdvanced] = useState(false);
  const [selectedCategory, setSelectedCategory] = useState(preferences.defaultCategory);
  const [selectedIntensity, setSelectedIntensity] = useState(preferences.defaultIntensity);

  // Load categories on mount
  useEffect(() => {
    loadCategories();
  }, [loadCategories]);

  // Update preferences when they change
  useEffect(() => {
    updatePreferences({
      defaultCategory: selectedCategory,
      defaultIntensity: selectedIntensity,
    });
  }, [selectedCategory, selectedIntensity, updatePreferences]);

  const handleBasicSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    
    if (!isValidName(name)) {
      return;
    }

    await getMotivation(name);
  };

  const handleAdvancedSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    
    if (!isValidName(name)) {
      return;
    }

    await getAdvancedMotivation({
      name,
      category: selectedCategory,
      intensity: selectedIntensity,
      include_timestamp: preferences.includeTimestamp,
      include_message_id: preferences.includeMessageId,
    });
  };

  const handleRandomQuote = async () => {
    if (!isValidName(name)) {
      return;
    }

    await getRandomQuote(name);
  };

  const intensityOptions = Array.from({ length: 10 }, (_, i) => i + 1);

  return (
    <>
      <Head>
        <title>Motivational App - Get Inspired Today!</title>
        <meta name="description" content="Get personalized motivational messages and quotes to boost your day. Choose your intensity and category for the perfect motivation." />
        <meta name="viewport" content="width=device-width, initial-scale=1" />
        <meta name="keywords" content="motivation, inspirational quotes, personal development, self-improvement" />
        <meta property="og:title" content="Motivational App - Get Inspired Today!" />
        <meta property="og:description" content="Get personalized motivational messages and quotes to boost your day." />
        <meta property="og:type" content="website" />
        <link rel="icon" href="/favicon.ico" />
      </Head>
      
      <main className="min-h-screen bg-gradient-to-br from-blue-50 via-indigo-50 to-purple-50 py-8 px-4">
        <div className="max-w-4xl mx-auto space-y-8">
          {/* Header */}
          <div className="text-center">
            <h1 className="text-4xl md:text-6xl font-bold bg-gradient-to-r from-blue-600 to-purple-600 bg-clip-text text-transparent mb-4">
              🎯 Motivational App
            </h1>
            <p className="text-xl text-gray-600 max-w-2xl mx-auto">
              Get personalized motivational messages and quotes to boost your day. 
              Choose your intensity and category for the perfect motivation.
            </p>
          </div>

          {/* Main Content */}
          <div className="grid md:grid-cols-2 gap-8">
            {/* Input Section */}
            <Card title="Get Your Motivation" variant="elevated">
              <form onSubmit={showAdvanced ? handleAdvancedSubmit : handleBasicSubmit} className="space-y-6">
                <Input
                  label="Your Name"
                  value={name}
                  onChange={setName}
                  placeholder="Enter your name here..."
                  disabled={loading}
                  required
                  error={name && !isValidName(name) ? 'Please enter a valid name (letters, spaces, hyphens, and apostrophes only)' : undefined}
                />

                {showAdvanced && (
                  <div className="space-y-4">
                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-2">
                        Category
                      </label>
                      <select
                        value={selectedCategory}
                        onChange={(e) => setSelectedCategory(e.target.value)}
                        className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                        disabled={loading}
                      >
                        <option value="general">General</option>
                        <option value="fitness">Fitness</option>
                        <option value="career">Career</option>
                        <option value="personal">Personal</option>
                      </select>
                    </div>

                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-2">
                        Intensity Level: {selectedIntensity}/10
                      </label>
                      <input
                        type="range"
                        min="1"
                        max="10"
                        value={selectedIntensity}
                        onChange={(e) => setSelectedIntensity(Number(e.target.value))}
                        className="w-full"
                        disabled={loading}
                      />
                      <div className="flex justify-between text-xs text-gray-500 mt-1">
                        <span>Gentle</span>
                        <span>Intense</span>
                      </div>
                    </div>
                  </div>
                )}

                <div className="flex flex-col sm:flex-row gap-3">
                  <Button
                    type="submit"
                    loading={loading}
                    disabled={!name.trim() || !isValidName(name)}
                    className="flex-1"
                  >
                    {loading ? 'Getting Motivation...' : 'Get Motivated! 🚀'}
                  </Button>

                  <Button
                    type="button"
                    variant="secondary"
                    onClick={handleRandomQuote}
                    disabled={!name.trim() || !isValidName(name) || loading}
                    className="flex-1"
                  >
                    Random Quote 🎲
                  </Button>
                </div>

                <Button
                  type="button"
                  variant="secondary"
                  onClick={() => setShowAdvanced(!showAdvanced)}
                  className="w-full"
                >
                  {showAdvanced ? 'Simple Mode' : 'Advanced Options'}
                </Button>
              </form>
            </Card>

            {/* Results Section */}
            <div className="space-y-6">
              {/* Current Message */}
              {currentMessage && (
                <Card title="Your Motivation" variant="elevated">
                  <div className="text-center space-y-4">
                    <div className="text-2xl">🎉</div>
                    <h3 className="text-xl font-semibold text-gray-900">
                      {currentMessage.message}
                    </h3>
                    <p className="text-gray-600">
                      Keep pushing forward, {currentMessage.name}!
                    </p>
                    {currentMessage.timestamp && (
                      <p className="text-sm text-gray-500">
                        Generated at: {new Date(currentMessage.timestamp).toLocaleString()}
                      </p>
                    )}
                    {currentMessage.message_id && (
                      <p className="text-xs text-gray-400">
                        ID: {currentMessage.message_id}
                      </p>
                    )}
                  </div>
                </Card>
              )}

              {/* Error Display */}
              {error && (
                <Alert
                  type="error"
                  message={error}
                  onClose={clearError}
                />
              )}

              {/* History */}
              {history.length > 0 && (
                <Card title="Recent Messages" variant="outlined">
                  <div className="space-y-3 max-h-64 overflow-y-auto">
                    {history.slice(0, 5).map((msg, index) => (
                      <div
                        key={msg.message_id || index}
                        className="p-3 bg-gray-50 rounded-lg border"
                      >
                        <p className="text-sm font-medium text-gray-900">
                          {msg.message}
                        </p>
                        <p className="text-xs text-gray-500 mt-1">
                          {msg.name} • {msg.timestamp ? new Date(msg.timestamp).toLocaleString() : 'Just now'}
                        </p>
                      </div>
                    ))}
                  </div>
                </Card>
              )}
            </div>
          </div>

          {/* Footer */}
          <div className="text-center text-gray-500 text-sm">
            <p>Built with ❤️ using Next.js and FastAPI</p>
            <p>Get motivated every day!</p>
          </div>
        </div>
      </main>
    </>
  );
}
