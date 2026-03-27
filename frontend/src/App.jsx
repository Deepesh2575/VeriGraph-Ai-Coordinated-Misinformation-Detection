import React, { useState, useEffect, useRef } from 'react';
import ForceGraph2D from 'react-force-graph-2d';
import { Activity, ShieldAlert, Users, Radio, CheckCircle, RefreshCw, Send } from 'lucide-react';
import './index.css';

function App() {
  const [data, setData] = useState({ nodes: [], links: [] });
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(true);
  const fgRef = useRef();

  // Live Data State
  const [liveData, setLiveData] = useState({ user_id: 'Live_User_1', text: '', target_user: 'U_10' });
  const [injecting, setInjecting] = useState(false);

  useEffect(() => {
    fetchData();
  }, []);

  const fetchData = async () => {
    try {
      const gRes = await fetch('http://localhost:8000/api/graph');
      const gData = await gRes.json();
      
      const sRes = await fetch('http://localhost:8000/api/stats');
      const sData = await sRes.json();

      if (gData.nodes) {
        setData(gData);
      }
      if (sRes.ok) {
        setStats(sData);
      }
    } catch (e) {
      console.error("Failed to fetch data", e);
    }
    setLoading(false);
  };

  const handleRunPipeline = async () => {
    alert("Pipeline running via CLI currently! Call main.py in terminal.");
    fetchData();
  };

  const handleLiveInject = async (e) => {
    e.preventDefault();
    if (!liveData.text) return;
    setInjecting(true);
    try {
      const response = await fetch('http://localhost:8000/api/analyze', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(liveData)
      });
      const resData = await response.json();
      if (resData.message === "Success") {
        await fetchData(); // Refresh graph to show the new animated node
        
        // Setup next node
        setLiveData({
          ...liveData, 
          text: '', 
          target_user: liveData.user_id, // chain them optionally
          user_id: `Live_User_${Math.floor(Math.random()*1000)}`
        });
      }
    } catch (err) {
      console.error("Failed to inject", err);
    }
    setInjecting(false);
  };

  return (
    <div className="dashboard-layout">
      
      {/* Sidebar Analytics Panel */}
      <div className="sidebar glass-panel" style={{ overflowY: 'auto' }}>
        <div className="header">
          <Activity size={32} color="#3b82f6" />
          <h1>VeriGraph Ai</h1>
        </div>

        <div className="stat-card glass-panel" style={{margin: '0 20px'}}>
          <div className="stat-label">Network Status</div>
          {stats?.precisionWarning ? (
            <div style={{display:'flex', alignItems:'center', gap:'8px', color:'#ef4444'}}>
              <ShieldAlert size={20} /> <span style={{fontWeight:600}}>High Coordinated Activity</span>
            </div>
          ) : (
            <div style={{display:'flex', alignItems:'center', gap:'8px', color:'#10b981'}}>
              <CheckCircle size={20} /> <span style={{fontWeight:600}}>Normal Operations</span>
            </div>
          )}
        </div>

        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', padding: '0 20px', gap: '10px' }}>
          <div className="stat-card" style={{padding: '0'}}>
            <div className="stat-label">Nodes (Users)</div>
            <div className="stat-value" style={{fontSize: '1.8rem', display:'flex', alignItems:'center', gap:'8px'}}>
              <Users size={20} color="#94a3b8" /> {stats?.totalNodes || '--'}
            </div>
          </div>

          <div className="stat-card" style={{padding: '0'}}>
            <div className="stat-label">Flagged Bots</div>
            <div className="stat-value danger" style={{fontSize: '1.8rem', display:'flex', alignItems:'center', gap:'8px'}}>
              <Radio size={20} color="#ef4444" /> {stats?.flaggedNodes || '--'}
            </div>
          </div>
        </div>

        <div className="legend" style={{ paddingBottom: '0' }}>
          <div className="stat-label">Graph Legend</div>
          <div className="legend-item">
            <div className="color-dot blue"></div> Normal User Profile
          </div>
          <div className="legend-item">
            <div className="color-dot red"></div> Flagged Coordinated Bot
          </div>
        </div>

        {/* LIVE INJECTION UI */}
        <div style={{padding: '0 20px', marginTop: '10px'}}>
          <div className="stat-label" style={{marginBottom: '5px'}}>Live Data Sandbox</div>
        </div>
        <form className="live-input-form" onSubmit={handleLiveInject}>
          <input 
            type="text" 
            placeholder="User ID (e.g. Bot_X)" 
            value={liveData.user_id}
            onChange={(e) => setLiveData({...liveData, user_id: e.target.value})}
            required
          />
          <input 
            type="text" 
            placeholder="Interacting With User" 
            value={liveData.target_user}
            onChange={(e) => setLiveData({...liveData, target_user: e.target.value})}
            required
          />
          <textarea 
            placeholder="Type a simulated post..." 
            rows="3"
            value={liveData.text}
            onChange={(e) => setLiveData({...liveData, text: e.target.value})}
            required
          />
          <button type="submit" className="primary" disabled={injecting} style={{display:'flex', justifyContent:'center', alignItems:'center', gap:'8px', padding: '10px', marginTop: '0'}}>
            <Send size={16} /> {injecting ? 'Analyzing NLP & Graph...' : 'Inject Live Node'}
          </button>
        </form>

      </div>

      {/* Main Graph View */}
      <div className="graph-container glass-panel">
        {loading ? (
          <div className="loading-container">
            <div className="spinner"></div>
            <div>Analyzing AI interactions... This may take a moment.</div>
            <div style={{fontSize: '0.8rem', opacity: 0.6}}>Wait until Python backend finishes generating graph.</div>
          </div>
        ) : data.nodes && data.nodes.length > 0 ? (
          <ForceGraph2D
            ref={fgRef}
            graphData={data}
            nodeLabel="id"
            nodeColor={node => node.color}
            nodeRelSize={1}
            nodeVal={node => node.val}
            linkColor={() => "rgba(255,255,255,0.1)"}
            backgroundColor="#0b0f19"
            onEngineStop={() => fgRef.current && fgRef.current.zoomToFit(400, 50)}
            cooldownTicks={100}
            enableNodeDrag={true}
            enablePanInteraction={true}
            enableZoomInteraction={true}
          />
        ) : (
          <div className="loading-container">
            <ShieldAlert size={48} color="#94a3b8" />
            <div style={{fontSize: '1.2rem', fontWeight: 600}}>No Network Data Found</div>
            <div>Please run python main.py backend first.</div>
            <button className="primary" onClick={handleRunPipeline} style={{width: 'auto'}}>Run Pipeline Manually</button>
          </div>
        )}
      </div>

    </div>
  );
}

export default App;
