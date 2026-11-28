#!/bin/sh
set -eu
n8n import:workflow --input=/demo/workflow.json
n8n publish:workflow --id=aulademoweb00001
exec n8n start
