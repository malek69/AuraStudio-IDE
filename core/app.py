import os
os.environ.setdefault("QTWEBENGINE_CHROMIUM_FLAGS", "--disable-gpu-compositing --disable-gpu-rasterization --enable-smooth-scrolling --js-flags=--max-old-space-size=1024")
import sys, os, signal, subprocess
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QSplitter, QWidget, QVBoxLayout,
    QHBoxLayout, QPushButton, QComboBox, QTabWidget, QScrollArea, QSizePolicy, QTextEdit,
    QLabel, QMessageBox, QListWidget, QInputDialog, QDockWidget
)
from PySide6.QtCore import QTimer, Qt
from tools.project_registry import ProjectRegistry
from tools.engine_tracker import EngineDriftTracker
from core.patcher import TimeMachinePatcher
from core.dock_workspace import DockWorkspaceManager
from core.config import StudioConfig
from core.i18n import tr
from modules.settings_pane import SettingsPane
from modules.twitch_overlay import TwitchOverlayManager
from modules.stream_tools import StreamAndPromptPane, MilestoneRibbon, MilestoneRibbon
from core.web_bridge import WebChatBridge
from modules.web_pane import CustomChatPane
from modules.terminal_pane import InteractiveConsolePane
from modules.emu_matrix import EmuMatrixPane, PROFILES
from modules.thea1200_deploy import Thea1200Deployer
from modules.emu_telemetry import EmuTelemetry
from modules.github_docs import GitHubDocsManager, GitHubPane
from modules.audio_player import AmigaAudioManager, WorkshopPane
from modules.demo_director_ui import DemoDirectorWidget
from modules.drift_ui import DriftSyncWidget

class AuraStudioIDE(QMainWindow):
    def __init__(self):
        super().__init__()
        self.ide_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        self.bg_processes = []
        self.current_pdir = None
        self.cfg = StudioConfig(self.ide_dir)
        self.overlay = TwitchOverlayManager()
        self.registry = ProjectRegistry()
        self.tracker = EngineDriftTracker()
        self.deployer = Thea1200Deployer()
        self.telemetry = EmuTelemetry()
        self.docs = GitHubDocsManager()
        self.audio = AmigaAudioManager()

        with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "theme.qss"), "r", encoding="utf-8") as fp:
            self._base_qss = fp.read()

        self.setWindowTitle("AuraStudio-IDE v0.7 - THEA1200 & Amiga ADA")
        self.resize(1680, 980)

        self.splitter = QSplitter(Qt.Horizontal)
        self.splitter.setHandleWidth(6)
        self.splitter.setChildrenCollapsible(False)
        self.splitter.splitterMoved.connect(lambda *_: (self.cfg.data.update({f"sizes_{self.mode_box.currentText()}": self.splitter.sizes()}), self.cfg.save()))
        splitter = self.splitter
        self.chat_pane = CustomChatPane(self)
        self.web = self.chat_pane.web
        self.web.setZoomFactor(1.25)
        self.bridge = WebChatBridge(self.web, lambda: self.current_pdir or self.ide_dir, self.on_bridge_done)
        lbox = QWidget(); llay = QVBoxLayout(lbox); llay.setContentsMargins(2,2,2,2); llay.addWidget(self.chat_pane, 1); splitter.addWidget(lbox)

        right = QWidget()
        ray = QVBoxLayout(right)
        ray.setSpacing(10)
        ray.setContentsMargins(12, 12, 12, 12)

        top = QHBoxLayout()
        self.project_box = QComboBox()
        self.project_box.addItems(self.registry.get_active_projects())
        lp = self.cfg.data.get("last_project", "")
        if lp and self.project_box.findText(lp) >= 0: self.project_box.setCurrentText(lp)
        self.project_box.currentTextChanged.connect(self.on_project_changed)
        self.lbl_p = QLabel(tr(self.cfg, "proj"))
        lbl_p = self.lbl_p
        lbl_p.setStyleSheet("font-size: 16px; font-weight: bold;")
        top.addWidget(lbl_p)
        top.addWidget(self.project_box, 1)
        self.mode_box = QComboBox(); self.mode_box.addItems(["2 Panele", "3 Panele", "Stream Twitch/YT"])
        self.mode_box.setCurrentText(self.cfg.data.get("layout_mode", "3 Panele"))
        self.mode_box.currentTextChanged.connect(self.apply_layout_mode)
        self.lbl_v = QLabel(tr(self.cfg, "view")); top.addWidget(self.lbl_v); top.addWidget(self.mode_box); b_ws = QPushButton("Okna / Układ"); b_ws.clicked.connect(lambda: self.ws.open_configurator()); top.addWidget(b_ws); b_rl = QPushButton("↻ Moduły"); b_rl.clicked.connect(lambda: (self.prof.clearHttpCache() if hasattr(self,"prof") else None, self.hot_reload_all())); top.addWidget(b_rl)
        ray.addLayout(top)

        emu_bar = QHBoxLayout(); self.emu_label = QLabel(); emu_bar.addWidget(self.emu_label, 1)
        ray.addLayout(emu_bar)
        self._telem_timer = QTimer(self); self._telem_timer.timeout.connect(self._sync_emu_banner); self._telem_timer.start(1000)
        self.ms_ribbon = MilestoneRibbon(lambda: self.current_pdir or self.ide_dir, self.overlay)

        self.dhost = QMainWindow(); self.dhost.setWindowFlags(Qt.Widget); self.dhost.setDockNestingEnabled(True); self.tabs = QTabWidget()
        tt = QWidget(); tl = QVBoxLayout(tt)
        self.console = InteractiveConsolePane(lambda: self.current_pdir or self.ide_dir, self.chat_pane.paste_text_into_chat, self)
        self.emu_matrix = EmuMatrixPane(lambda: self.current_pdir or self.ide_dir, self.console.send_command, self); self.emu_matrix.prof_box.currentTextChanged.connect(self._sync_emu_banner); self.emu_matrix.on_change = self._sync_emu_banner; self.emu_matrix.pkg_box.currentTextChanged.connect(self._sync_emu_banner)
        _emu_sc = QScrollArea(); _emu_sc.setWidgetResizable(True); _emu_sc.setFrameShape(QScrollArea.Shape.NoFrame); _emu_sc.setWidget(self.emu_matrix); _emu_sc.setMinimumHeight(24); _emu_sc.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Ignored)
        tl.setContentsMargins(2, 2, 2, 2); tl.addWidget(_emu_sc, 1); self.tabs.addTab(tt, "Testy Emu")
        self.demo_ui = DemoDirectorWidget()
        self.tabs.addTab(self.demo_ui, "Sceny")

        self.workshop_pane = WorkshopPane(lambda: self.current_pdir or self.ide_dir, self.launch_workbench, self.audio, self)
        self.tabs.addTab(self.workshop_pane, "Warsztat")

        prog_tab = QWidget()
        play = QVBoxLayout(prog_tab)
        self.github_pane = GitHubPane(lambda: self.current_pdir or self.ide_dir, lambda: self.project_box.currentText(), self)
        self.tabs.addTab(self.github_pane, "GitHub")
        self.settings_pane = SettingsPane(self.cfg, self.overlay, self._refresh_stream_overlay, self)
        self.stream_pane = StreamAndPromptPane(lambda: self.current_pdir or self.ide_dir, self.chat_pane.paste_text_into_chat, self.overlay, self.ms_ribbon.reload, self)
        self.ms_ribbon.on_sync = self.stream_pane._load_milestones
        self.ms_ribbon.paste_chat = getattr(self, "paste_to_chat", None)
        self.tabs.addTab(self.stream_pane, "Prompty")
        self.tabs.addTab(self.settings_pane, "Config")
        self.ws = DockWorkspaceManager(self.dhost, self.cfg)
        self.d1 = self.ws.register("milestones", tr(self.cfg,"docks")[0], self.ms_ribbon, Qt.TopDockWidgetArea)
        self.d_emu = self.ws.register("emu", "Testy Emu", tt, Qt.TopDockWidgetArea)
        for k, t, w in [("sceny","Sceny",self.demo_ui),("warsztat","Warsztat",self.workshop_pane),("github","GitHub & Wiki",self.github_pane),("prompty","Prompty",self.stream_pane),("config","Config",self.settings_pane)]:
            self.dhost.tabifyDockWidget(self.d_emu, self.ws.register(k, t, w, Qt.TopDockWidgetArea))
        self.d_emu.raise_()
        self.d3 = self.ws.register("console", tr(self.cfg,"docks")[2], self.console, Qt.BottomDockWidgetArea)
        self.dhost.splitDockWidget(self.d1, self.d_emu, Qt.Horizontal)
        ray.addWidget(self.dhost, 1)
        for _dk_item in (self.d1, self.d_emu, self.ms_ribbon, tt, self.demo_ui, self.workshop_pane, self.github_pane, self.stream_pane, self.settings_pane): _dk_item.setMinimumHeight(24); _dk_item.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Ignored)
        self.dhost.resizeDocks([self.d1, self.d_emu], [250, 600], Qt.Horizontal); self.dhost.resizeDocks([self.d1, self.d3], [230, 510], Qt.Vertical)
        self.ws.load_preset("_auto")

        cb = QHBoxLayout()
        for l, f in [("Wklej do Konsoli", self.console.paste_and_run), ("Wklej wynik do Czatu", self.console.push_output_to_chat), ("Cofnij (Git)", self.undo_last)]: b=QPushButton(l); b.clicked.connect(f); cb.addWidget(b)
        llay.addLayout(cb); pb = QHBoxLayout()
        for l, f in [("Uruchom App Amiga", self.emu_matrix.launch_selected_test), ("Uruchom Build", self.run_build), ("THEA1200 USB", self.deploy_usb)]: b=QPushButton(l); b.clicked.connect(f); pb.addWidget(b)
        ray.addLayout(pb)

        self.mid_pane = right; self.right_dock = QWidget(); self.rd_lay = QVBoxLayout(self.right_dock); self.rd_lay.setContentsMargins(6,6,6,6); self.rd_host = QMainWindow(); self.rd_host.setWindowFlags(Qt.Widget); self.rd_lay.addWidget(self.rd_host, 1)
        splitter.addWidget(right); splitter.addWidget(self.right_dock)
        self.term_tab_lay = tl
        self.setCentralWidget(splitter)
        self.current_pdir = None
        self.current_diffs = []
        self.apply_layout_mode(self.mode_box.currentText())
        if self.project_box.count() > 0:
            self.hot_reload_all()

    def _spawn_tracked(self, cmd, cwd, shell=False):
        self.bg_processes = [p for p in self.bg_processes if p.poll() is None]
        proc = subprocess.Popen(cmd, cwd=cwd, shell=shell, start_new_session=True)
        self.bg_processes.append(proc)
        return proc

    def _cleanup_processes(self):
        for proc in self.bg_processes:
            if proc.poll() is None:
                try:
                    os.killpg(os.getpgid(proc.pid), signal.SIGTERM)
                except OSError:
                    proc.terminate()
        self.bg_processes.clear()

    def on_bridge_done(self, ok, msg):
        if ok:
            QMessageBox.information(self, "AI Bridge", msg)
            self.apply_layout_mode(self.mode_box.currentText())
            if self.project_box.count() > 0:
                self.hot_reload_all()
        else:
            QMessageBox.warning(self, "AI Bridge - Błąd", msg)

    def _sync_emu_banner(self, prof_name=None):
        if not hasattr(self, "emu_matrix") or not hasattr(self, "emu_label"): return
        self.emu_label.setText(self.telemetry.collect_live(self.emu_matrix, getattr(self, "console", None), self.current_pdir))

    def _load_proj_tabs(self, name, pdir, proj):
        if isinstance(proj, dict) and proj.get("tabs"): return proj["tabs"]
        if pdir and os.path.isfile(os.path.join(pdir, ".aurastudio.json")):
            try:
                with open(os.path.join(pdir, ".aurastudio.json"), encoding="utf-8") as f:
                    t = json.load(f).get("tabs")
                    if t: return t
            except Exception: pass
        for d in (os.path.expanduser("~/.aurastudio/profiles"), os.path.join(self.cfg.base_dir, "profiles")):
            for fn in os.listdir(d) if os.path.isdir(d) else []:
                if fn.endswith(".json"):
                    try:
                        with open(os.path.join(d, fn), encoding="utf-8") as f:
                            jd = json.load(f)
                            if jd.get("name") == name and jd.get("tabs"): return jd["tabs"]
                    except Exception: pass
        return None

    def hot_reload_all(self):
        import importlib, sys
        for m in ["modules.emu_audit","modules.emu_matrix","modules.emu_telemetry","core.wiki_engine","core.milestones"]:
            if m in sys.modules: importlib.reload(sys.modules[m])
        if hasattr(self, "emu_matrix"): self.emu_matrix.refresh_pkg_list(); self.emu_matrix.run_arch_audit()
        self.on_project_changed(self.project_box.currentText())

    def on_project_changed(self, name):
        if not name or name not in self.registry.projects:
            return
        self.cfg.data["last_project"] = name; self.cfg.save()
        proj = self.registry.projects[name]
        th = proj.get("theme", "#0b132b;#2563eb")
        bg, ac = th.split(";") if ";" in th else ("#0b132b", "#2563eb")
        self.setStyleSheet(self._base_qss.replace("#0b132b", bg).replace("#2563eb", ac).replace("#38bdf8", ac))
        self.current_pdir = self.registry.find_local_path(name)
        allowed = self._load_proj_tabs(name, self.current_pdir, proj)
        for i in range(self.tabs.count()):
            t = self.tabs.tabText(i)
            self.tabs.setTabVisible(i, True if t == "Config" or not allowed else (t in allowed))
        if hasattr(self, "settings_pane") and hasattr(self.settings_pane, "load_project_editor"):
            self.settings_pane.load_project_editor(name)
        self.console.set_project_dir(self.current_pdir); self.emu_matrix.run_arch_audit(); self.stream_pane.select_for_project(name); self.ms_ribbon.reload(); self.github_pane.reload(); (self.stream_pane._load_milestones() if hasattr(self.stream_pane, "_load_milestones") else None)
        info = self.telemetry.parse_config(project_dir=self.current_pdir)
        self._sync_emu_banner()
        self.emu_label.setStyleSheet(f"background: #0f172a; color: #38bdf8; border: 1px solid {ac}; padding: 10px; border-radius: 6px; font-size: 15px; font-weight: bold;")
        eng_dir = self.registry.find_local_path("Aura3D AGA Engine")
        self.current_diffs = self.tracker.compare_game_with_engine(self.current_pdir, eng_dir) if proj.get("engine_sync") else []
        if hasattr(self, "drift_ui"): self.drift_ui.refresh(self.current_pdir, eng_dir)
        self.github_pane.reload()
        self.demo_ui.load_project(self.current_pdir)
        self.workshop_pane.reload()
        for a in self.audio.scan_audio(self.current_pdir):
            if hasattr(self, "audio_list"): self.audio_list.addItem(a["path"])
        

    def sync_engine_diffs(self):
        if not self.current_diffs:
            QMessageBox.information(self, "Radar Silnika", "Brak niezsynchronizowanych zmian silnika (engine/audio/tools).")
            return
        conflicts = [d["rel"] for d in self.current_diffs if "KONFLIKT" in d["status"]]
        if conflicts and QMessageBox.question(self, "Konflikt wersji silnika", "W repozytorium silnika są nowsze pliki:\n" + "\n".join(conflicts) + "\n\nNadpisać mimo to?") != QMessageBox.Yes:
            return
        count = sum(1 for d in self.current_diffs if self.tracker.push_to_engine(d["game_file"], d["engine_file"])[0])
        QMessageBox.information(self, "Radar Silnika", f"Zsynchronizowano: {count} plików silnika!")
        try:
            self.on_project_changed(self.project_box.currentText())
        except Exception as e:
            print("[WARN] Init:", e)

    def launch_workbench(self):
        if self.current_pdir:
            wb = os.path.join(self.current_pdir, "tools", "solaris_workbench.py")
            if os.path.exists(wb):
                self._spawn_tracked(["python3", wb], cwd=self.current_pdir)

    def sync_readme_docs(self):
        if not self.current_pdir: return
        _, msg = self.docs.sync_readme_roadmap(self.current_pdir, self.project_box.currentText())
        self.progress_view.setPlainText(self.docs.summarize_recent_commits(self.current_pdir))
        QMessageBox.information(self, "GitHub Docs", msg)

    def generate_docs(self):
        if not self.current_pdir:
            return
        nxt = self.docs.suggest_next_version(self.current_pdir)
        ver, ok = QInputDialog.getText(self, "Wersja", "Numer wersji (wykryto automatycznie):", text=nxt)
        if ok and ver:
            s = self.progress_view.toPlainText()
            _, msg = self.docs.append_changelog(self.current_pdir, ver, s, s)
            QMessageBox.information(self, "GitHub Docs", msg)

    def run_build(self):
        cmd = self.registry.projects[self.project_box.currentText()]["build_cmd"]
        if self.current_pdir:
            self._spawn_tracked(cmd, cwd=self.current_pdir, shell=True)

    def deploy_usb(self):
        if self.current_pdir:
            _, msg = self.deployer.deploy_project(self.current_pdir, self.project_box.currentText().replace(":", "").replace(" ", "_"))
            QMessageBox.information(self, "THEA1200 USB", msg)

    def undo_last(self):
        if self.current_pdir:
            _, msg = TimeMachinePatcher(self.current_pdir).undo_last()
            QMessageBox.information(self, "Time Machine", msg)

    def closeEvent(self, e):
        m = self.cfg.data.get("layout_mode", "2 Panele")
        self.cfg.data[f"sizes_{m}"] = self.splitter.sizes()
        self.cfg.data["dock_state"] = bytes(self.dhost.saveState()).hex(); self.cfg.save()
        self.ws.save_preset("_auto"); self._cleanup_processes(); self.console.cleanup()
        self.chat_pane.cleanup()
        super().closeEvent(e)


    def _refresh_stream_overlay(self):
        p = self.project_box.currentText()
        hw = self.emu_label.text()
        task = self.cfg.data.get("stream_task", "Kodowanie 68k AGA")
        self.overlay.update_overlay(p, task, hw)
        cur = self.project_box.currentText(); self.registry.reload()
        self.project_box.blockSignals(True); self.project_box.clear(); self.project_box.addItems(self.registry.get_active_projects())
        if self.project_box.findText(cur)>=0: self.project_box.setCurrentText(cur)
        self.project_box.blockSignals(False)
        ecur = self.emu_matrix.prof_box.currentText(); all_e = list(self.emu_matrix.get_all_profiles().keys())
        self.emu_matrix.prof_box.blockSignals(True); self.emu_matrix.prof_box.clear(); self.emu_matrix.prof_box.addItems(all_e)
        if self.emu_matrix.prof_box.findText(ecur)>=0: self.emu_matrix.prof_box.setCurrentText(ecur)
        self.emu_matrix.prof_box.blockSignals(False)
        self.lbl_p.setText(tr(self.cfg, "proj")); self.lbl_v.setText(tr(self.cfg, "view"))
        for idx, t in enumerate(tr(self.cfg, "tabs")): self.tabs.setTabText(idx, t)
        for dk, t in zip((self.d1, self.d2, self.d3), tr(self.cfg, "docks")): dk.setWindowTitle(t)
        pass

    def apply_layout_mode(self, mode):
        self.cfg.data["layout_mode"] = mode
        self.stream_pane.anon_enabled = False
        self.console.anon_mode = False
        self.web.setZoomFactor(1.25)
        self.chat_pane.url_edit.setEchoMode(self.chat_pane.url_edit.EchoMode.Normal)
        self.dhost.tabifyDockWidget(self.d_emu, self.ws.docks["github"]); self.dhost.tabifyDockWidget(self.d_emu, self.ws.docks["prompty"])
        if mode == "3 Panele":
            self.rd_host.addDockWidget(Qt.TopDockWidgetArea, self.ws.docks["github"]); self.ws.docks["github"].show()
            self.right_dock.show()
            self.splitter.setSizes(self.cfg.data.get("sizes_3 Panele", [580, 560, 540]))
        elif mode == "Stream Twitch/YT":
            self.stream_pane.anon_enabled = True
            self.console.anon_mode = True
            self.chat_pane.url_edit.setEchoMode(self.chat_pane.url_edit.EchoMode.Password)
            self.web.setZoomFactor(1.35)
            self.rd_host.addDockWidget(Qt.TopDockWidgetArea, self.ws.docks["prompty"]); self.ws.docks["prompty"].show()
            self.right_dock.show()
            self.resize(1600, 900)
            self.splitter.setSizes(self.cfg.data.get("sizes_Stream Twitch/YT", [540, 520, 540]))
            self.overlay.update_overlay(self.project_box.currentText(), self.cfg.data.get("stream_task", "Stream Dev"), self.emu_label.text())
        else:
            pass
            self.right_dock.hide()
            self.splitter.setSizes(self.cfg.data.get("sizes_2 Panele", [840, 840]))

if __name__ == "__main__":
    app = QApplication(sys.argv)
    win = AuraStudioIDE()
    win.show()
    sys.exit(app.exec())
