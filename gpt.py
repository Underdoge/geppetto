import weechat
from dotenv import load_dotenv
import os
import json
import re

SCRIPT_NAME = 'gpt'
SCRIPT_AUTHOR = 'underdoge'
SCRIPT_VERSION = '1.0.0'
SCRIPT_LICENSE = 'none'
SCRIPT_DESC = 'queries gpt for responses'

weechat.register(SCRIPT_NAME, SCRIPT_AUTHOR, SCRIPT_VERSION,
                 SCRIPT_LICENSE, SCRIPT_DESC, 'unload_script', 'UTF-8')

weechat.hook_command(SCRIPT_NAME, SCRIPT_DESC,
                     '[args]', 'args can be any text.', 'args', 'gpt', '')


def unload_script(*args, **kwargs):
    """Function called when the script is unloaded."""
    weechat.prnt("", f"[{SCRIPT_NAME}] script unloaded")
    return weechat.WEECHAT_RC_OK


def my_process_cb(data, command, rc, out, err):
    data = json.loads(data)
    if rc == weechat.WEECHAT_HOOK_PROCESS_ERROR:
        weechat.prnt(data["buffer"], "Error with command '%s'" % command)
        return weechat.WEECHAT_RC_OK
    if rc > 0:
        weechat.prnt(data["buffer"], "return_code = %d" % rc)
    if out:
        out = json.loads(out)
        if out["choices"]:
            if data["output"]:
                if data["chatgeppeto"]:
                    name = "ChatGeppetto: "
                else:
                    name = ""
                weechat.command(data["buffer"], data["instructions"] + f" {name}" + out["choices"][0]["message"]["content"])
            else:
                weechat.prnt(data["buffer"], out["choices"][0]["message"]["content"])
        else:
            weechat.prnt(data["buffer"], "No content found in the response.")

            weechat.prnt(data["buffer"], "No content found in the response.")
    if err:
        weechat.prnt(data["buffer"], "stderr: %s" % err)
    return weechat.WEECHAT_RC_OK


def gpt(data, buffer, args):
    load_dotenv("/home/underdoge/.weechat/python/.env")
    api_key=os.environ.get("OPENAI_API_KEY")
    api_endpoint = os.environ.get("API_ENDPOINT")
    project_id = os.environ.get("OPENAI_PROJECT")
    organization_id = os.environ.get("OPENAI_ORGANIZATION")
    buffer_output = True if re.search(r" -bo", args) else False
    chat_geppeto = True if re.search(r" -bog", args) else False
    model = re.search(r" -model (\S+)", args).group(1) if re.search(r" -model (\S+)", args) else "gpt-5-nano"
    instructions = args.replace(f" -model {model}", "") if re.search(r" -model (\S+)", args) else args
    instructions = re.sub(r" -bog", "", instructions).strip()
    instructions = re.sub(r" -bo", "", instructions).strip()
    name_len = len("ChatGeppetto: ") if chat_geppeto else 0
    data = {
        "model": model,
        "messages": [
            {"role": "system", "content": f"You answer general questions and provide information on a wide range of topics{(". Keep your answer under " + str(411-name_len-len(instructions)) + " characters.") if buffer_output else "."}"},
            {"role": "user", "content": instructions}
        ]
    }
    options = {
        "httpheader": "\n".join([
            "Content-Type: application/json",
            f"Authorization: Bearer {api_key}",
            f"OpenAI-Organization: {organization_id}",
            f"OpenAI-Project: {project_id}"
        ]),
        "postfields": json.dumps(data)
    }
    cb_options = {"buffer": buffer, "output": buffer_output, "chatgeppeto": chat_geppeto, "instructions": instructions}

    weechat.hook_process_hashtable(f"url:{api_endpoint}", options, 30000, "my_process_cb", json.dumps(cb_options))

    weechat.prnt(buffer, f"[{SCRIPT_NAME}] Fetching: {instructions}")
    return weechat.WEECHAT_RC_OK
