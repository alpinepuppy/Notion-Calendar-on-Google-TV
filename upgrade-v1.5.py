from pathlib import Path
import re

p = Path('app/src/main/java/com/calendarwall/tv/MainActivity.java')
s = p.read_text()
def change(old,new):
    global s
    assert s.count(old) == 1, old[:100]
    s = s.replace(old,new,1)
def cut(start,end):
    global s
    a=s.index(start); b=s.index(end,a); s=s[:a]+s[b:]
cut('    private LinearLayout taskPane, taskRows;', '    private TextView error;')
cut('        LinearLayout split = new LinearLayout(this);', '        web = new WebView(this);')
change('        web = new WebView(this);','        calendarPane = root;\n        web = new WebView(this);')
for imp in ['org.json.JSONArray','android.graphics.Typeface','android.graphics.drawable.GradientDrawable','android.widget.LinearLayout','android.widget.ScrollView']:
    change('import '+imp+';\n','')
change('    private boolean failed, menuOpen, nativeNavigation;', '    private boolean failed, menuOpen, nativeNavigation, returnedToCalendar;')
change('        s.setJavaScriptEnabled(true);','''        // Desktop Chromium identity before first navigation.
        java.util.regex.Matcher chrome = java.util.regex.Pattern.compile("Chrome/([0-9.]+)").matcher(s.getUserAgentString());
        String version = chrome.find() ? chrome.group(1) : "120.0.0.0";
        s.setUserAgentString("Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/" + version + " Safari/537.36");
        s.setJavaScriptEnabled(true);
        s.setTextZoom(100);''')
change('                CookieManager.getInstance().flush();\n            }','''                CookieManager.getInstance().flush();
                if (isCalendar(url)) {
                    v.evaluateJavascript("(function(){if(innerWidth>=1200)return;var m=document.querySelector('meta[name=viewport]');if(!m){m=document.createElement('meta');m.name='viewport';document.head.appendChild(m);}m.content='width=1280';})()", null);
                } else if (isWorkspaceLanding(url) && !returnedToCalendar) {
                    handler.postDelayed(() -> {
                        if (web != null && url.equals(web.getUrl()) && !returnedToCalendar) {
                            returnedToCalendar = true;
                            web.loadUrl(HOME);
                        }
                    }, 1800);
                }
            }''')
change('        if (state == null || web.restoreState(state) == null) loadHome();','        loadHome(); // Preserve cookies, not a stale workspace URL.')
change('    private void loadHome() {','''    private boolean isCalendar(String url) {
        if (url == null) return false;
        Uri u = Uri.parse(url);
        return "https".equalsIgnoreCase(u.getScheme()) && ("calendar.notion.com".equalsIgnoreCase(u.getHost()) || "calendar.notion.so".equalsIgnoreCase(u.getHost()));
    }
    private boolean isWorkspaceLanding(String url) {
        if (url == null) return false;
        Uri u = Uri.parse(url);
        String host = u.getHost(), path = u.getPath();
        if (!"https".equalsIgnoreCase(u.getScheme()) || host == null || path == null) return false;
        if (!(host.equalsIgnoreCase("app.notion.com") || host.equalsIgnoreCase("www.notion.so") || host.equalsIgnoreCase("notion.so") || host.equalsIgnoreCase("www.notion.com") || host.equalsIgnoreCase("notion.com"))) return false;
        // Do not interrupt authentication or callback URLs.
        if (u.getQuery() != null || u.getFragment() != null) return false;
        return path.equals("/") || path.isEmpty() || path.matches("/(?:p/)?[A-Za-z0-9_-]*[a-fA-F0-9]{32}/?");
    }
    private void loadHome() {
        returnedToCalendar = false;''')
change('                else if (taskFocused) focusCalendar(); else focusTasks();','                else if (!isCalendar(web.getUrl())) loadHome();')
cut('        if (taskFocused && (k == KeyEvent.KEYCODE_DPAD_LEFT', '        if (!nativeNavigation && (k == KeyEvent.KEYCODE_DPAD_LEFT')
change('                if(k==KeyEvent.KEYCODE_DPAD_RIGHT && pointer.x>=calendarPane.getWidth()-3) { focusTasks(); return true; }\n','')
cut('        boolean handled=super.dispatchKeyEvent(e);', '    private void evaluateSchedule() {')
s=s.replace('    private void evaluateSchedule() {','        return super.dispatchKeyEvent(e);\n    }\n\n    private void evaluateSchedule() {',1)
change('            focusCalendar();','            web.requestFocus();')
change('            "Return to calendar", "Notion sign-in / open calendar",','            "Close settings", "Open desktop Notion Calendar",')
change('        if (path.equals("/api/tasks")) {\n            taskRequest(body);\n        } else if (path.equals("/api/settings")) {','        if (path.equals("/api/settings")) {')
change('case "home": wakeManually(); focusCalendar(); loadHome(); break;', 'case "home": wakeManually(); web.requestFocus(); loadHome(); break;')
change('.put("zone",now.getTimeZone().getID()).put("tasks",taskJson()).toString();','.put("zone",now.getTimeZone().getID()).toString();')
assert not re.search(r'taskPane|taskFocused|TaskList|taskJson|focusTasks|focusCalendar|taskRequest',s)
p.write_text(s)
p=Path('app/src/main/java/com/calendarwall/tv/ControlServer.java'); s=p.read_text(); assert ' || path.equals("/api/tasks")' in s; p.write_text(s.replace(' || path.equals("/api/tasks")',''))
p=Path('app/src/main/assets/control.html'); s=p.read_text(); s=re.sub(r'\n\.task-summary[^\n]*','',s); s=re.sub(r'<section><div class="row"><h2>To-do &amp; chores</h2>.*?</section>','',s,flags=re.S); s=s.replace('v1.4','v1.5').replace('Calendar and checklist controls','Calendar controls').replace(",taskSignature='',taskItems=[]",'').replace('renderTasks(s.tasks||[]);','').replace("$(path==='tasks'?'taskMessage':'message')","$('message')").replace("if(path==='tasks')$('taskMessage').textContent=e.message;",''); a=s.index('function taskChange('); b=s.index("$('disconnect').addEventListener",a); s=s[:a]+s[b:]; s=s.replace("taskSignature='';taskItems=[];$('taskText').value='';$('taskMessage').textContent='';",''); assert 'task' not in s.lower(); p.write_text(s)
Path('app/src/main/java/com/calendarwall/tv/TaskList.java').unlink(); Path('tests/TaskListTest.java').unlink()
p=Path('tests/ControlServerTest.java'); s=p.read_text(); s='\n'.join(l for l in s.splitlines() if '/api/tasks' not in l)+'\n'; s=s.replace('writes.get()!=3','writes.get()!=2').replace('17 HTTP','14 HTTP'); s=s.replace('            if(writes.get()!=2)', '            expect(send("POST","/api/tasks",HOST,KEY,"http://"+HOST,"{}"),404,"Unknown endpoint");\n            if(writes.get()!=2)'); p.write_text(s)
p=Path('app/build.gradle'); s=p.read_text().replace('versionCode 5','versionCode 6').replace("versionName '1.4'","versionName '1.5'"); p.write_text(s)
p=Path('README.md'); s=p.read_text().split('## Checklist (retained in 1.4)')[0].replace('Notion Calendar TV 1.4','Notion Calendar TV 1.5').replace('passed 17 integration checks','passed 14 integration checks'); s+='\n## Version 1.5\nDesktop Chromium user agent and wider calendar viewport, full-width calendar, no checklist or checklist API. Start at the official calendar URL on each launch while keeping cookies. If login lands on the ordinary workspace, retry calendar once; short Back outside the calendar also returns to it. Desktop rendering and authentication must be tested on the actual TV.\n'; p.write_text(s)
