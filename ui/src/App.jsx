import React, { useState, useEffect, useRef } from 'react';
import { 
  Plus, 
  MessageSquare, 
  Settings, 
  Cpu, 
  Brain, 
  Send, 
  User, 
  Zap, 
  Maximize2,
  Server
} from 'lucide-react';
import { motion, AnimatePresence } from 'framer-motion';
import axios from 'axios';
import './index.css';

const API = 'http://localhost:8000';
const CELLS = ['Matrix', 'Synth', 'Cortex'];

// @service[MitoCoreConversationalUI] layer:FRONTEND
const App = () => {
  const [input, setInput] = useState('');
  const [messages, setMessages] = useState([]);
  const [isProcessing, setIsProcessing] = useState(false);
  const [hwProfile, setHwProfile] = useState(null);
  const [health, setHealth] = useState(null); // null until the first check
  const [activeModels, setActiveModels] = useState({});
  const [showConfig, setShowConfig] = useState(false);
  const [currentStep, setCurrentStep] = useState(null); // 'Matrix', 'Synth', 'Cortex'
  
  const scrollRef = useRef(null);
  const textareaRef = useRef(null);

  useEffect(() => {
    fetchStatus();
  }, []);

  useEffect(() => {
    if (scrollRef.current) {
      scrollRef.current.scrollTop = scrollRef.current.scrollHeight;
    }
  }, [messages, currentStep]);

  const fetchStatus = async () => {
    try {
      const res = await axios.get(`${API}/status`);
      setHwProfile(res.data.profile);
      setActiveModels(res.data.models);
      setHealth({ backend: true, ollama: res.data.ollama, missing: res.data.missing });
    } catch (err) {
      setHealth({ backend: false });
      console.error("Status check failed:", err);
    }
  };

  const handleUpdateConfig = async (cell, model) => {
    const name = model.trim();
    if (!name) return fetchStatus(); // Left empty: show the model still in use.
    try {
      const res = await axios.post(`${API}/config/models`, { [cell]: name });
      setActiveModels(res.data.active_models);
    } catch (err) {
      console.error("Model update failed:", err);
      fetchStatus();
    }
  };

  const adjustTextarea = () => {
    if (textareaRef.current) {
      textareaRef.current.style.height = 'auto';
      textareaRef.current.style.height = `${textareaRef.current.scrollHeight}px`;
    }
  };

  const handleSend = async () => {
    if (!input.trim() || isProcessing) return;
    
    const userMsg = input.trim();
    setInput('');
    setMessages(prev => [...prev, { role: 'user', content: userMsg }]);
    setIsProcessing(true);
    
    const steps = [];
    try {
      setCurrentStep('Matrix');
      const history = messages.filter(m => m.role !== 'error').map(({ role, content }) => ({ role, content }));
      const res = await fetch(`${API}/chat`, {
        method: 'POST',
        headers: { 'content-type': 'application/json' },
        body: JSON.stringify({ text: userMsg, history })
      });
      if (!res.ok) throw new Error(`The backend answered ${res.status}.`);

      // Each line is one finished cell, so the progress shown is the real progress.
      const reader = res.body.pipeThrough(new TextDecoderStream()).getReader();
      let rest = '', finished = false;
      for (;;) {
        const { value, done } = await reader.read();
        if (done) break;
        const lines = (rest + value).split('\n');
        rest = lines.pop();
        for (const event of lines.filter(Boolean).map(l => JSON.parse(l))) {
          if (event.error) throw new Error(event.error);
          if (event.done) {
            finished = true;
            setMessages(prev => [...prev, { role: 'assistant', content: steps.at(-1).text, steps: steps.slice(0, -1), metadata: event }]);
          } else {
            steps.push(event);
            setCurrentStep(CELLS[steps.length] ?? 'Cortex');
          }
        }
      }
      if (!finished) throw new Error('The answer stopped halfway. Please try again.');
    } catch (err) {
      const offline = err instanceof TypeError;
      setMessages(prev => [...prev, { role: 'error', content: offline ? 'The backend is not running. Start it with start_hospital.ps1.' : err.message }]);
    } finally {
      setIsProcessing(false);
      setCurrentStep(null);
      fetchStatus();
    }
  };

  return (
    <div className="app-shell flex h-screen w-full text-white relative">
      {/* Ambient Viral Elements */}
      <div className="ambient-bg" />
      <div className="glow-orb-top" />

      {/* Sidebar - Pro Style */}
      <aside className="sidebar">
        <button className="new-chat-btn" onClick={() => setMessages([])}>
          <Plus size={16} />
          <span>New Session</span>
        </button>
        
        <div className="streams flex-1 space-y-2 overflow-y-auto mt-2">
          <div className="text-[10px] font-black text-gray-500 uppercase tracking-widest pl-2 mb-4 opacity-70">Active Streams</div>
          <div className="flex items-center gap-3 p-3 bg-white/5 rounded-xl cursor-default border border-white/5 shadow-inner">
            <MessageSquare size={16} className="text-cyan-400" />
            <span className="text-sm font-semibold truncate tracking-wide">MitoCore General</span>
          </div>
        </div>

        {/* Hardware Footer */}
        <div className="mt-auto pt-6 border-t border-white/5 space-y-5">
          <div className="flex justify-between items-center text-xs">
            <div className="flex items-center gap-2 text-gray-400 font-mono tracking-wide">
              <Cpu size={14} className="text-purple-400" />
              <span>{hwProfile?.gpu_name?.split(' ')[0] || 'GPU'}</span>
            </div>
            <span className="text-[10px] font-black tracking-widest text-cyan-400 uppercase border border-cyan-500/30 px-2 py-0.5 rounded-md bg-cyan-500/10">
              {hwProfile?.tier || 'SYNC'}
            </span>
          </div>
          <div className="h-1.5 w-full bg-black/50 rounded-full overflow-hidden border border-white/5">
            <motion.div 
              initial={{ width: 0 }}
              animate={{ width: `${hwProfile?.vram_total_gb ? (hwProfile.vram_free_gb / hwProfile.vram_total_gb) * 100 : 0}%` }}
              className="h-full bg-cyan-500 shadow-[0_0_15px_#06b6d4]"
            />
          </div>
          <button 
            onClick={() => setShowConfig(!showConfig)}
            className="w-full flex items-center justify-between p-3.5 rounded-xl hover:bg-white/[0.03] border border-transparent hover:border-white/5 transition-all group"
          >
            <div className="flex items-center gap-3 text-sm font-medium text-gray-400 group-hover:text-white">
              <Settings size={16} />
              <span>Engine Settings</span>
            </div>
            <Maximize2 size={12} className="text-gray-600 group-hover:text-cyan-400 transition-colors" />
          </button>
        </div>
      </aside>

      {/* Main Chat Container */}
      <main className="chat-container">
        {/* Superior Glass Header */}
        <header className="chat-header">
          <div className="chat-header-pill">
            <span className="flex items-center gap-2 text-[#94a3b8]">
              <Server size={12} className={health?.ollama ? 'text-green-400' : 'text-amber-400'} /> 
              {!health ? 'CHECKING' : !health.backend ? 'BACKEND OFF' : health.ollama ? 'OLLAMA READY' : 'OLLAMA OFF'}
            </span>
            <div className="w-px h-4 bg-white/10" />
            <span className="flex items-center gap-2 text-cyan-400">
              <Brain size={12} /> 
              MITOCORE_ORCHESTRATOR
            </span>
          </div>
        </header>

        <div ref={scrollRef} className="messages-stream">
          {messages.length === 0 && !currentStep && (
            <div className="flex-1 flex flex-col items-center justify-center opacity-40 mt-10">
              <div className="w-24 h-24 mb-6 relative flex items-center justify-center">
                 <div className="absolute inset-0 bg-cyan-500 blur-3xl opacity-20 rounded-full" />
                 <Brain size={48} className="text-white relative z-10 drop-shadow-2xl" />
              </div>
              <h2 className="text-3xl font-black tracking-tighter italic" style={{ fontFamily: 'Outfit, sans-serif' }}>MITOCORE-AI</h2>
              <p className="text-[10px] font-bold tracking-[0.4em] mt-3 text-cyan-100 uppercase">Organic Neural Fusion</p>
            </div>
          )}

          {health && (!health.backend || !health.ollama || health.missing.length > 0) && (
            <div role="status" className="max-w-2xl mx-6 mb-4 p-4 rounded-xl border border-amber-400/40 text-sm text-amber-200">
              {!health.backend ? 'The backend is not running. Start it with start_hospital.ps1.'
                : !health.ollama ? 'Ollama is not running. Start it, then try again.'
                : `Not installed yet: ${health.missing.join(', ')}. Run "ollama pull" for each.`}
            </div>
          )}

          {messages.map((msg, idx) => (
            <div key={idx} className={`message-wrapper ${msg.role === 'assistant' ? 'bg-white/[0.01] border-y border-white/[0.02]' : ''}`}>
              <div className={`message-avatar ${msg.role === 'user' ? 'user-avatar' : 'ai-avatar'}`}>
                {msg.role === 'user' ? <User size={16} className="text-gray-400" /> : <Brain size={18} className="text-black" />}
              </div>
              <div className="message-content">
                <div className="font-mono text-[10px] text-gray-500 uppercase tracking-[0.2em] mb-2 font-bold flex items-center gap-2">
                  {msg.role === 'user' ? 'You' : msg.role === 'error' ? 'Could not answer' : 'MitoCore Nucleus'}
                </div>
                {msg.content}
                {msg.steps?.length > 0 && (
                  <details className="mt-4 text-sm text-gray-400">
                    <summary className="cursor-pointer">How the cells got here</summary>
                    {msg.steps.map(s => (
                      <div key={s.cell} className="mt-3 pl-4 border-l border-white/10">
                        <div className="text-xs text-cyan-400">{s.cell} · {s.model}</div>
                        {s.text}
                      </div>
                    ))}
                  </details>
                )}
                {msg.metadata && (
                  <div className="meta-block">
                    <span className="text-cyan-400 flex items-center gap-2"><Zap size={10}/> {msg.metadata.seconds}s</span>
                    <span className="text-purple-400 border-l border-white/10 pl-4">{msg.metadata.tier} SUITE</span>
                  </div>
                )}
              </div>
            </div>
          ))}

          {/* Neural Progression Status (Inline Signaling System) */}
          {currentStep && (
            <div className="message-wrapper">
              <div className="message-avatar ai-avatar">
                <Brain size={18} className="text-black" />
              </div>
              <div className="message-content w-full max-w-2xl">
                <div className="font-mono text-[10px] text-gray-500 uppercase tracking-[0.2em] font-bold flex items-center justify-between">
                  <span>MitoCore Nucleus</span>
                  <span className="text-cyan-500 animate-pulse">ESTABLISHING SYNAPSE...</span>
                </div>
                
                <div className="neural-pipeline-container">
                  <div className="pipeline-track" />
                  <div className="pipeline-fill overflow-hidden relative" style={{ 
                    width: currentStep === 'Matrix' ? '10%' : currentStep === 'Synth' ? '50%' : currentStep === 'Cortex' ? '90%' : '100%' 
                  }}>
                     <div className="data-stream" />
                  </div>
                  
                  <div className="neural-status-indicator mt-4">
                    <div className={`status-node ${currentStep === 'Matrix' ? 'text-cyan-300' : 'text-gray-500'}`}>
                      <div className={`dot ${currentStep === 'Matrix' ? 'active' : 'completed'}`} />
                      <span>[1] MATRIX</span>
                    </div>
                    
                    <div className={`status-node ${currentStep === 'Synth' ? 'text-cyan-300' : currentStep === 'Cortex' ? 'text-gray-500' : 'text-gray-700'}`}>
                      <div className={`dot ${currentStep === 'Synth' ? 'active' : currentStep === 'Cortex' ? 'completed' : ''}`} />
                      <span>[2] SYNTH</span>
                    </div>
                    
                    <div className={`status-node ${currentStep === 'Cortex' ? 'text-cyan-300' : 'text-gray-700'}`}>
                      <div className={`dot ${currentStep === 'Cortex' ? 'active' : ''}`} />
                      <span>[3] CORTEX</span>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          )}
        </div>

        {/* Premium Input Pill */}
        <footer className="input-container">
          <div className="input-pill">
            <textarea
              ref={textareaRef}
              rows={1}
              value={input}
              onChange={(e) => {
                setInput(e.target.value);
                adjustTextarea();
              }}
              onKeyDown={(e) => {
                if (e.key === 'Enter' && !e.shiftKey && !e.nativeEvent.isComposing) {
                  e.preventDefault();
                  handleSend();
                }
              }}
              placeholder="Ask anything..."
              aria-label="Message"
              className="chat-input"
            />
            <button 
              onClick={handleSend}
              aria-label="Send"
              disabled={!input.trim() || isProcessing}
              className="send-btn"
            >
              <Send size={16} strokeWidth={2.5} />
            </button>
          </div>
        </footer>
      </main>

      {/* Config Overlay (Sidebar-Style) */}
      <AnimatePresence>
        {showConfig && (hwProfile && (
          <motion.div 
            initial={{ x: '100%' }}
            animate={{ x: 0 }}
            exit={{ x: '100%' }}
            className="fixed inset-y-0 right-0 w-80 bg-[#050505] border-l border-white/10 p-8 z-50 shadow-2xl flex flex-col gap-10"
          >
            <div className="flex items-center justify-between">
              <h2 className="text-xs font-black tracking-[0.3em] uppercase text-gray-500">Engine Settings</h2>
              <button onClick={() => setShowConfig(false)} aria-label="Close settings" className="text-gray-500 hover:text-white"><Plus size={18} className="rotate-45" /></button>
            </div>

            <div className="space-y-8">
              {Object.entries(activeModels).map(([cell, model]) => (
                <div key={cell} className="space-y-3">
                  <label className="text-[10px] text-gray-500 font-bold uppercase tracking-widest">{cell} Specialist{cell === 'Echo' && ' (not used yet)'}</label>
                  <input 
                    type="text"
                    aria-label={`${cell} model`}
                    value={model} 
                    onChange={(e) => setActiveModels(prev => ({ ...prev, [cell]: e.target.value }))}
                    onBlur={(e) => handleUpdateConfig(cell, e.target.value)}
                    className="w-full bg-white/5 border border-white/5 rounded-xl p-4 text-xs font-mono text-cyan-200 outline-none focus:border-cyan-500/30"
                  />
                </div>
              ))}
            </div>

            <div className="mt-auto p-4 bg-cyan-500/5 rounded-2xl border border-white/5">
              <div className="flex gap-3 mb-2">
                <Zap size={14} className="text-cyan-400" />
                <span className="text-[10px] font-black tracking-widest">LOCAL_SOVEREIGNTY</span>
              </div>
              <p className="text-[9px] text-gray-500 leading-relaxed">
                Hardware: {hwProfile.gpu_name}<br/>
                Tier: {hwProfile.tier} Suite Active.
              </p>
            </div>
          </motion.div>
        ))}
      </AnimatePresence>
    </div>
  );
};

export default App;
