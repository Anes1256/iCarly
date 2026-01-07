// server.js
const WebSocket = require("ws");
const wss = new WebSocket.Server({ port: 8080 });

const peers = [];

wss.on("connection", function connection(ws) {
  peers.push(ws);

  ws.on("message", function incoming(message) {
    // pošalji svima osim pošiljaocu
    peers.forEach(peer => {
      if(peer !== ws && peer.readyState === WebSocket.OPEN) {
        peer.send(message);
      }
    });
  });

  ws.on("close", () => {
    const index = peers.indexOf(ws);
    if(index > -1) peers.splice(index, 1);
  });
});

console.log("Signal server running on ws://localhost:8080");
