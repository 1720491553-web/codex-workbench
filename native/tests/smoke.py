import os,tempfile,time
from pathlib import Path
from PySide6.QtWidgets import QApplication
from codex_desktop.design import apply_style,Confirmation
from codex_desktop.storage import Store,Lease
from codex_desktop.mock_runtime import MockRuntime,MockCredentials
from codex_desktop.app import Window
from codex_desktop.configuration import ConfigManager
os.environ.update(QT_QPA_PLATFORM="offscreen",CODEX_SUITE_QA="1",CODEX_SUITE_MOCK="1")
out=Path(os.environ.get("QA_OUTPUT","dist/qa"))
out.mkdir(parents=True,exist_ok=True)
app=QApplication([])
apply_style(app)
def wait_for(fn):
    until=time.monotonic()+13
    while time.monotonic()<until:
        app.processEvents()
        if fn():return
        time.sleep(.025)
    raise RuntimeError("UI timeout")
with tempfile.TemporaryDirectory() as temp:
    os.environ.update(CODEX_SUITE_DATA=temp,CODEX_HOME=temp+'/codex')
    st=Store();rt=MockRuntime(st)
    win=Window('workbench',st,MockCredentials(),rt)
    c,r=win.panels
    win.show()
    try:
        c.start_gateway()
        assert c.route.count()==4
        assert c.effort.count()>=7
        c.apply_config()
        assert (Path(temp)/'codex/config.toml').is_file()
        ConfigManager(st).rollback()
        print('mock catalog/apply/rollback OK')
        win.message.hide()
        r.start_service()
        win.switch('remote',False)
        wait_for(lambda:r.ticket)
        r.pair_mock.click()
        wait_for(lambda:r.devices.rowCount()==1)
        for permit in [False,True]:
            r.simulate.click()
            wait_for(lambda:r.approvals.count()==1)
            assert not r.approvals.isVisible()
            assert not r.approve_btn.isEnabled()
            wait_for(lambda:r.approve_btn.isEnabled())
            assert r.command.toPlainText()=='echo offline-validation'
            app.processEvents()
            win.grab().save(str(out/'desktop-approval.png'))
            (r.approve_btn if permit else r.deny_btn).click()
            wait_for(lambda:r.approvals.count()==0)
        r.simulate.click()
        wait_for(lambda:r.approvals.count()==1)
        r.call("simulate",callback=r.show_status)
        wait_for(lambda:r.approvals.count()==2)
        assert r.approvals.isVisible()
        r.approvals.setCurrentIndex(1)
        assert not r.approve_btn.isEnabled()
        wait_for(lambda:r.deny_btn.isEnabled())
        remaining=r.approvals.itemData(0)
        r.deny_btn.click()
        wait_for(lambda:r.approvals.count()==1)
        assert not r.approve_btn.isEnabled()
        assert not r.approvals.isVisible() and r.action_id==remaining
        wait_for(lambda:r.deny_btn.isEnabled())
        r.deny_btn.click()
        wait_for(lambda:r.approvals.count()==0)
        print('mock pairing, approval, rejection and queued approval guard OK')
        dialog=Confirmation(win,'应用 Codex 配置','将备份 config.toml，添加本机提供商，并更新默认模型、模型目录和思考强度。重新打开 Codex 后生效。')
        dialog.show()
        app.processEvents()
        dialog.grab().save(str(out/'desktop-confirm.png'))
        dialog.reject()
        win.message.hide()
        win.resize(780,555)
        app.processEvents()
        win.grab().save(str(out/'window-small.png'))
        win.switch("channels",False)
        app.processEvents()
        wait_for(lambda:win.stack.currentWidget().horizontalScrollBar().maximum()==0);win.grab().save(str(out/'window-small2.png'))
        print('small window',win.size())
    finally:
        win.quit()
        rt.close()
        st.close()
