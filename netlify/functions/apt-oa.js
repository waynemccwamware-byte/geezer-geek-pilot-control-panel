// GeezerGeek Pilot shared airport service — OurAirports (every airport: by code ?id=, by name or city ?q=). See ggp-airport.js.
exports.handler = require('../lib/cors')(require('../lib/ourairports').handler);
