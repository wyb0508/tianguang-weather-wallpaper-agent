"""Check AppKit validation before dispatching a weather selection."""
from pathlib import Path
import shutil
import subprocess
import sys
import unittest


ROOT = Path(__file__).resolve().parents[1]


@unittest.skipUnless(sys.platform == "darwin" and shutil.which("osascript"), "requires AppKit")
class StatusMenuTest(unittest.TestCase):
    def test_menu_update_preserves_actions(self):
        for host in ("templates/host.js", "examples/track-weather-menu/host.js"):
            with self.subTest(host=host):
                source = (ROOT / host).read_text().split("function initialize(){")[0]
                source += """
function run(){
 $.NSApplication.sharedApplication;
 handler=$.TARGET.alloc.init;menu=newMenu();
 statusItem=$.NSStatusBar.systemStatusBar.statusItemWithLength(-1);statusItem.menu=menu;
 let stored='小雨',sent;
 get=()=>stored;save=(k,v)=>{if(k==='manualWeather')stored=v};
 send=(k,v)=>{if(k==='weatherOverride')sent=v};
 buildWeatherMenu();
 const sub=weatherParent.submenu;
 if(!Number(weatherItems.get('小雨').state))throw Error('未恢复手动天气');
 for(const key of [...weatherChoices,'live']){
  menu.update;sub.update;
  const row=weatherItems.get(key);
  if(!Number(weatherParent.enabled)||!Number(row.enabled))throw Error('菜单被禁用');
  sub.performActionForItemAtIndex(sub.indexOfItem(row));
  if(sent!==key||stored!==key||!Number(row.state))throw Error('未应用选择 '+key);
 }
}
""".replace("TARGET", "WeatherMenuTarget" if host.startswith("templates/") else "MountainMenuTarget")
                subprocess.run(["osascript", "-l", "JavaScript", "-"], input=source, text=True, check=True)
