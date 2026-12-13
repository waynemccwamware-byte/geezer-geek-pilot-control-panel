// GeezerGeek Pilot shared airport service — openAIP (Canada: ?f=ca_apt&q= / &ids=). See ggp-airport.js.
exports.handler = require('../lib/cors')(require('../lib/openaip').handler);
