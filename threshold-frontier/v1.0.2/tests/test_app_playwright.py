"""Browser regression for the R12 table, Excel and report UI; run with Python Playwright + Chromium."""
if __name__ == "__main__":
    from pathlib import Path
    import json, os, sys, tempfile
    from playwright.sync_api import sync_playwright
    app=Path(sys.argv[1] if len(sys.argv)>1 else "docs/frontier.html").resolve()
    with sync_playwright() as p:
        browser=p.chromium.launch(headless=True,executable_path=os.environ.get("CHROMIUM_PATH","/usr/bin/chromium"),args=["--no-sandbox"])
        pg=browser.new_page(viewport={"width":1360,"height":950},accept_downloads=True)
        err=[]
        pg.on("pageerror",lambda e:err.append(str(e)))
        pg.goto(app.as_uri())
        def status():return pg.locator("#status").inner_text()
        def compute():pg.locator("#run").click();assert not status(),status()
        def result():
            with pg.expect_download() as dl:pg.locator("#save").click()
            return json.loads(Path(dl.value.path()).read_text())
        def normalize(x):
            return x["nominal_count"],x["nominal_contrast"],x["models"]
        reports=[]
        for preset in ["manufacturing","water_monitoring","laboratory_quality","photovoltaics"]:
            pg.locator("#preset").select_option(preset)
            assert pg.locator("#tablePanel").is_visible(),status()
            assert pg.locator("#tableBody tr").count()>=8
            table=result()
            assert table["version"]=="1.0.2"
            assert table["models"][0]["worst_margin_at_error"]<=table["models"][1]["worst_margin_at_error"]+1e-12
            pg.locator("#csvMode").click();compute();csv=result()
            assert normalize(table)==normalize(csv)
            pg.locator("#tableMode").click();compute();assert normalize(table)==normalize(result())
            reports.append({"preset":preset,"K":table["nominal_count"],"table_csv_identical":True})
        pg.locator("#clearRows").click()
        assert pg.locator("#tableBody tr").count()==1
        for i,row in enumerate([(200,3,"day-A"),(250,2,"day-A"),(195,-4,"day-A")],1):
            if i>1:pg.locator("#addRow").click()
            for label,value in zip(["measurement","contrast","group"],row):
                pg.get_by_label(f"{label} row {i}",exact=True).fill(str(value))
        pg.locator("#lower").fill("200");pg.locator("#upper").fill("1300")
        pg.locator("#reserve").fill("0");pg.locator("#budget").fill("1")
        compute();manual=result();assert manual["nominal_count"]==2
        assert "A is nominally ahead" in pg.locator("#plainResult").inner_text()
        pg.get_by_label("Remove row 3",exact=True).click();compute()
        assert pg.locator("#tableBody tr").count()==2
        pg.locator("#addRow").click()
        pg.get_by_label("contrast row 3",exact=True).fill("2")
        pg.locator("#run").click();assert "Invalid measurement" in status();assert pg.locator("#save").is_disabled()
        pg.locator("#startPV").click();assert not status()
        pg.locator("#budget").fill("0");pg.locator("#reserve").fill("0");compute()
        assert all(x["certificate"]["status"]=="censored_through_cap" for x in result()["models"])
        pg.locator("#csvMode").click()
        pg.locator("#rows").fill("measurement,contrast,group\nNaN,2,x")
        pg.locator("#run").click();assert "Invalid measurement" in status()
        pg.locator("#startPV").click()
        pv=result()
        # Import the actual downloadable workbook through the native file input.
        with pg.expect_download() as dl:pg.locator("#template").click()
        template=Path(dl.value.path()).read_bytes()
        assert template==(app.parent/"TDRF_Input_Template.xlsx").read_bytes()
        pg.locator("#file").set_input_files({"name":"TDRF_Input_Template.xlsx","mimeType":"application/vnd.openxmlformats-officedocument.spreadsheetml.sheet","buffer":template})
        pg.get_by_text("Imported 9 rows from worksheet Data.",exact=False).wait_for()
        assert pg.locator("#save").is_disabled() and pg.locator("#report").is_disabled()
        compute();assert normalize(result())==normalize(pv)
        with pg.expect_download() as dl:pg.locator("#report").click()
        report=Path(dl.value.path()).read_text()
        assert "Engineering decision report" in report and "Conditional robustness" in report and "Print / Save PDF" in report
        pg.locator("#budget").fill("3");assert pg.locator("#save").is_disabled() and pg.locator("#report").is_disabled()
        compute();assert pg.locator("#report").is_enabled()
        pg.locator("#file").set_input_files({"name":"broken.xlsx","mimeType":"application/vnd.openxmlformats-officedocument.spreadsheetml.sheet","buffer":b"bad"})
        pg.get_by_text("Import failed.",exact=False).wait_for();assert pg.locator("#report").is_disabled()
        pg.locator("#startPV").click()
        pg.screenshot(path=os.environ.get("R12_SCREENSHOT","/tmp/r12_app_desktop.png"),full_page=True)
        pg.set_viewport_size({"width":390,"height":844})
        pg.screenshot(path=os.environ.get("R12_MOBILE_SCREENSHOT","/tmp/r12_app_mobile.png"),full_page=True)
        assert not err,err
        browser.close()
        print(json.dumps({"preset_table_csv_equivalence":reports,"manual_input":True,"add_remove_clear":True,"invalid_input":True,"zero_budget":True,"optional_export":True,"xlsx_import":True,"download_report":True,"stale_export_blocked":True,"desktop_mobile_rendered":True,"page_errors":len(err)},indent=2))
