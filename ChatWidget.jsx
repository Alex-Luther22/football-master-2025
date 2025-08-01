import { useState } from 'react';

const ChatWidget = () => {
  const [showChat, setShowChat] = useState(false);

  return (
    <div style={{ position: 'fixed', bottom: 20, right: 20, zIndex: 1000 }}>
      {showChat ? (
        <div style={{
          width: 350,
          height: 500,
          borderRadius: 12,
          boxShadow: '0 5px 15px rgba(0,0,0,0.2)',
          overflow: 'hidden',
          display: 'flex',
          flexDirection: 'column'
        }}>
          <div style={{
            background: '#3b82f6',
            color: 'white',
            padding: 12,
            display: 'flex',
            justifyContent: 'space-between',
            alignItems: 'center'
          }}>
            <span style={{ fontWeight: 600 }}>Chat de Soporte</span>
            <button 
              onClick={() => setShowChat(false)}
              style={{
                background: 'transparent',
                border: 'none',
                color: 'white',
                cursor: 'pointer',
                fontSize: 18
              }}
            >
              ×
            </button>
          </div>
          
          <iframe
            src="https://app.emergent.sh/chat"
            style={{
              flex: 1,
              border: 'none',
              width: '100%',
              height: '100%'
            }}
            title="Chat Emergent"
          />
        </div>
      ) : (
        <button
          onClick={() => setShowChat(true)}
          style={{
            background: '#3b82f6',
            color: 'white',
            border: 'none',
            borderRadius: '50%',
            width: 60,
            height: 60,
            cursor: 'pointer',
            boxShadow: '0 4px 10px rgba(0,0,0,0.15)',
            fontSize: 24
          }}
        >
          💬
        </button>
      )}
    </div>
  );
};

export default ChatWidget;
