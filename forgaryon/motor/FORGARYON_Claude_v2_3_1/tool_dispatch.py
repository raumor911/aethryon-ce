"""Host-side dispatch only. The caller manages Claude authentication and conversation."""
from forgaryon_claude import execute

def dispatch(tool_name, tool_input):
    if tool_name != 'forgaryon_execute':
        return {'ok':False, 'errors':['Unknown tool'], 'result':None}
    if not isinstance(tool_input,dict):
        return {'ok':False, 'errors':['Tool input must be object'], 'result':None}
    return execute(tool_input.get('operation'), tool_input.get('payload',{}))
