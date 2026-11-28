#!/usr/bin/env node
'use strict';

// Fara argumente: server MCP. Cu argumente: CLI-ul (ca upb-moodle), vezi mcp_server.main.
require('../lib/run').launch('mcp', process.argv.slice(2));
