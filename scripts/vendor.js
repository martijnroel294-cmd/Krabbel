// Kopieert PeerJS uit node_modules naar www, zodat de app niet afhankelijk is van een CDN.
const fs = require('fs'), path = require('path');
const src = path.join(__dirname, '..', 'node_modules', 'peerjs', 'dist', 'peerjs.min.js');
const dst = path.join(__dirname, '..', 'www', 'peerjs.min.js');
if (!fs.existsSync(src)) { console.error('peerjs niet gevonden. Draai eerst: npm install'); process.exit(1); }
fs.copyFileSync(src, dst);
console.log('PeerJS gekopieerd naar www/peerjs.min.js');
