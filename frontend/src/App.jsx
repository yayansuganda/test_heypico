import React, { useState } from 'react';
import { Container, Paper, TextField, IconButton, Box, Typography } from '@mui/material';
import SendIcon from '@mui/icons-material/Send';
import axios from 'axios';

const API_URL = import.meta.env.VITE_APP_API_URL || 'http://localhost:8000/api/query';

const ChatMessage = ({ text, type, mapUrl, directionsUrl }) => (
  <Box 
    sx={{
      display: 'flex',
      justifyContent: type === 'user' ? 'flex-end' : 'flex-start',
      mb: 2,
    }}
  >
    <Paper
      elevation={2}
      sx={{
        p: 2,
        maxWidth: '70%',
        backgroundColor: type === 'user' ? '#e3f2fd' : '#fff',
      }}
    >
      {text && <Typography>{text}</Typography>}
      {mapUrl && (
        <Box sx={{ mt: 2 }}>
          <iframe
            src={mapUrl}
            width="100%"
            height="300"
            style={{ border: 0 }}
            allowFullScreen={true}
            loading="lazy"
            referrerPolicy="no-referrer-when-downgrade"
          />
          {directionsUrl && (
            <Typography variant="body2" sx={{ mt: 1 }}>
              <a href={directionsUrl} target="_blank" rel="noopener noreferrer">
                Open in Google Maps
              </a>
            </Typography>
          )}
        </Box>
      )}
    </Paper>
  </Box>
);

function App() {
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (event) => {
    event.preventDefault();
    if (!input.trim()) return;

    const userMessage = { text: input, type: 'user' };
    setMessages((prevMessages) => [...prevMessages, userMessage]);
    setInput('');
    setLoading(true);

    try {
      const response = await axios.post(API_URL, {
        prompt: input
      });

      const botMessage = {
        type: 'bot',
        text: 'Here\'s what I found:',
        mapUrl: response.data.map_url,
        directionsUrl: response.data.directions_url
      };
      setMessages((prevMessages) => [...prevMessages, botMessage]);
    } catch (error) {
      const errorMessage = {
        type: 'bot',
        text: `Error: ${error?.response?.data?.detail || 'Something went wrong'}`,
      };
      setMessages((prevMessages) => [...prevMessages, errorMessage]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <Container maxWidth="md" sx={{ height: '100vh', py: 4 }}>
      <Paper 
        elevation={3}
        sx={{
          height: '100%',
          display: 'flex',
          flexDirection: 'column',
          backgroundColor: '#f5f5f5',
        }}
      >
        <Box sx={{ 
          flex: 1,
          overflowY: 'auto',
          p: 2,
          display: 'flex',
          flexDirection: 'column',
        }}>
          {messages.map((msg, idx) => (
            <ChatMessage 
              key={idx} 
              text={msg.text}
              type={msg.type}
              mapUrl={msg.mapUrl}
              directionsUrl={msg.directionsUrl}
            />
          ))}
        </Box>

        <Box component="form" onSubmit={handleSubmit} sx={{ p: 2, backgroundColor: 'white' }}>
          <Box sx={{ display: 'flex', gap: 1 }}>
            <TextField
              fullWidth
              value={input}
              onChange={(e) => setInput(e.target.value)}
              placeholder="Ask for directions or nearby places..."
              disabled={loading}
              variant="outlined"
              size="small"
            />
            <IconButton 
              type="submit" 
              color="primary"
              disabled={loading || !input.trim()}
            >
              <SendIcon />
            </IconButton>
          </Box>
        </Box>
      </Paper>
    </Container>
  );
}

export default App;