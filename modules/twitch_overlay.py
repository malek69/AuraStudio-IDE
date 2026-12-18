import html, os

HTML_TEMPLATE = """<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<meta http-equiv="refresh" content="3">
<meta http-equiv="Cache-Control" content="no-store">
<style>
body { margin: 0; background: transparent; font-family: sans-serif; }
.hud { background: rgba(15, 23, 42, 0.88); border: 1px solid #06b6d4; border-radius: 8px;
       padding: 10px 16px; color: #e2e8f0; display: inline-block; box-shadow: 0 0 12px rgba(6, 182, 212, 0.35); }
.title { color: #38bdf8; font-weight: bold; font-size: 15px; margin-bottom: 4px; }
.detail { font-size: 13px; color: #94a3b8; }
</style>
</head>
<body>
<div class="hud">
  <div class="title">{channel} | {project}</div>
  <div class="detail">Cel: {task} | Sprzet: {hardware}</div>
</div>
</body>
</html>"""

class TwitchOverlayManager:
    def __init__(self):
        self.output_path = os.path.expanduser("~/.aurastudio/obs_overlay.html")

    def update_overlay(self, project, current_task, hardware_info, channel="TWITCH.TV/MALECZEK69"):
        os.makedirs(os.path.dirname(self.output_path), exist_ok=True)
        out = (HTML_TEMPLATE
               .replace("{channel}", html.escape(str(channel or "TWITCH.TV/MALECZEK69")))
               .replace("{project}", html.escape(str(project)))
               .replace("{task}", html.escape(str(current_task)))
               .replace("{hardware}", html.escape(str(hardware_info))))
        tmp = self.output_path + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            f.write(out)
        os.replace(tmp, self.output_path)
        return self.output_path
