import React, { useState, useEffect, useRef } from 'react';
import ReactECharts from 'echarts-for-react';
import './App.css';
const TrafficChart = ({ history }) => {
  const option = {
    backgroundColor: 'transparent', title: { text: 'Telemetria de Rede (Throughput)', textStyle: { color: '#e94560' } },
    tooltip: { trigger: 'axis' }, legend: { data: ['Throughput (Kbps)'], textStyle: { color: '#fff' } },
    xAxis: { type: 'category', boundaryGap: false, data: history.timestamps, axisLabel: { color: '#fff' } },
    yAxis: { type: 'value', axisLabel: { formatter: '{value} Kbps', color: '#fff' } },
    series: [{ name: 'Throughput (Kbps)', type: 'line', data: history.data, smooth: true, areaStyle: { color: '#e94560' }, lineStyle: { color: '#e94560' }}]
  };
  return <ReactECharts option={option} style={{ height: '500px', width: '100%' }} />;
};
// Componente para o Log de Alertas de Segurança (VERSÃO CORRIGIDA)
const AlertLog = ({ alerts }) => (
  <div className="alerts-log">
    <h2>Diario de Bordo da Missao</h2>
    <ul>
      {alerts.map((alert, index) => (
        <li key={index} className={`alert-item alert-${alert.severity?.toLowerCase()}`}>
          <div className="alert-header">
            <span className="alert-ip">
              {/* Renderiza o ícone da bandeira usando a classe CSS */}
              <span className={`fi fi-${alert.geo?.country_code?.toLowerCase()}`}></span>
              {alert.ip}
            </span>
            <span className="alert-time">{new Date(alert.timestamp * 1000).toLocaleTimeString()}</span>
          </div>
          <span className="alert-hostname">{alert.geo?.hostname}</span>
          <span className="alert-reason">{alert.reason}</span>
          <span className="alert-action">{alert.action}</span>
        </li>
      ))}
    </ul>
  </div>
);
function App() {
  const [throughputHistory, setThroughputHistory] = useState({ timestamps: [], data: [] });
  const [alerts, setAlerts] = useState([]);
  const [isConnected, setIsConnected] = useState(false);
  const ws = useRef(null);
  useEffect(() => {
    function connect() {
      ws.current = new WebSocket('ws://localhost:8000/ws/data');
      ws.current.onopen = () => setIsConnected(true);
      ws.current.onclose = () => { setIsConnected(false); setTimeout(connect, 5000); };
      ws.current.onmessage = (event) => {
        const message = JSON.parse(event.data);
        if (message.type === 'throughput_data') {
          const timestamp = Object.keys(message.payload)[0];
          const data = message.payload[timestamp];
          setThroughputHistory(prev => {
            const kbps = ((data.bytes_total || 0) * 8) / 1024;
            const time = new Date(parseInt(timestamp) * 1000).toLocaleTimeString();
            return { timestamps: [...prev.timestamps, time].slice(-60), data: [...prev.data, kbps.toFixed(2)].slice(-60) };
          });
        } else if (message.type === 'security_alert') {
          setAlerts(prev => [message.payload, ...prev.slice(0, 49)]);
        }
      };
    }
    connect();
    return () => { if (ws.current) ws.current.close(); };
  }, []);
  return (
    <div className="App">
      <header className="App-header"><h1>Projeto Apollo - Painel de Comando</h1><div className="status">
        Link com o Centro de Controle: <span style={{ color: isConnected ? '#52c41a' : '#e94560' }}>{isConnected ? 'Ativo' : 'Inativo'}</span>
      </div></header>
      <main className="main-content">
        <div className="chart-container"><TrafficChart history={throughputHistory} /></div>
        <AlertLog alerts={alerts} />
      </main>
    </div>
  );
}
export default App;
