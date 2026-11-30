import streamlit as st
import pandas as pd
import subprocess
import json
import os
from collections import Counter
from html import escape
from pathlib import Path
from contextlib import closing
import plotly.express as px
import plotly.graph_objects as go
from datetime import date, datetime, time, timedelta

st.set_page_config(page_title="Live Production Dashboard | MES Intelligence", layout="wide", initial_sidebar_state="collapsed")
st.markdown("""<style>
[data-testid=stHeader]{height:1.8rem;background:transparent}
[data-testid=stAppDeployButton],.stAppDeployButton,[data-testid=stDeployButton],[data-testid=stMainMenu],[data-testid=stToolbarActions],.stDeployButton,#MainMenu,footer{display:none!important;visibility:hidden!important;pointer-events:none!important}
[data-testid=stToolbar]{visibility:visible!important}
[data-testid=stSidebarCollapsedControl],[data-testid=collapsedControl]{visibility:visible!important;display:flex!important}
.block-container{padding-top:.65rem!important;padding-bottom:.5rem!important;padding-left:1.4rem!important;padding-right:1.4rem!important;max-width:100%!important}
[data-testid=stAppViewContainer] .main .block-container{padding-top:.65rem!important}
[data-testid=stMainBlockContainer] > [data-testid=stVerticalBlock]{gap:.4rem}
[data-testid=stMainBlockContainer] > [data-testid=stVerticalBlock] > [data-testid=stElementContainer]:has(style):not(:has(.live-head)){display:none}
[data-testid=stHeader]{height:1.4rem}
[data-testid=stMarkdownContainer] .el-board{row-gap:5px}
[data-testid=stMarkdownContainer] p{margin-bottom:0}
[data-testid=stMarkdownContainer] .live-head,[data-testid=stMarkdownContainer] .shift-strip,[data-testid=stMarkdownContainer] .mini-kpis,[data-testid=stMarkdownContainer] .el-board{position:relative;display:flow-root;box-sizing:border-box}
[data-testid=stMarkdownContainer] .shift-strip,[data-testid=stMarkdownContainer] .el-board{display:grid}
[data-testid=stMarkdownContainer] .mini-kpis{display:flex}
[data-testid=stMarkdownContainer] .live-head{margin-bottom:4px}
[data-testid=stMarkdownContainer] .shift-strip{margin-bottom:3px}
[data-testid=stMarkdownContainer] .el-board{padding-bottom:5px}
[data-testid=stMarkdownContainer] .mini-kpis{padding-bottom:5px}
[data-testid=stPlotlyChart]{margin-top:0}
[data-testid=stMarkdownContainer] .el-kpi,[data-testid=stMarkdownContainer] .mini-kpi{height:auto;line-height:1.35;align-self:stretch}
[data-testid=stMetricValue]{font-size:1.15rem!important}
[data-testid=stMetricLabel] p{font-size:.72rem!important}
[data-testid=stMetricValue] > div{white-space:normal!important;overflow:visible!important;text-overflow:clip!important}
[data-testid=stHeading] h2,[data-testid=stHeading] h3{font-size:1rem!important;padding:0!important}
.live-head{display:grid!important;grid-template-columns:minmax(0,1fr) auto minmax(0,1fr);align-items:center;gap:12px;background:#fff;color:#123052;border:0;border-bottom:3px solid #123052;border-radius:0;padding:5px 12px 7px;margin-bottom:3px;min-height:64px;box-sizing:border-box}.shift-strip{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:6px}.shift-strip div{border-radius:6px;padding:4px 8px;color:white;font-size:11px;text-align:center;overflow-wrap:anywhere}.shift-a{background:#2563eb}.shift-b{background:#0f766e}.shift-c{background:#7c3aed}
.live-logo{grid-column:1;justify-self:start;display:flex;align-items:center;min-width:0}.live-logo img{display:block;width:auto;height:46px;max-width:min(100%,195px);object-fit:contain}.live-head strong{grid-column:2;justify-self:center;font-size:clamp(23px,2.5vw,36px);font-weight:800;line-height:1.1;letter-spacing:-.7px;color:#123052;white-space:nowrap}.live-head .header-spacer{grid-column:3}
.mini-kpis{display:flex;gap:6px;flex-wrap:wrap}.mini-kpi{flex:1 1 82px;min-width:0;box-sizing:border-box;border:1px solid #b9cce0;border-left:4px solid #2563eb;background:#eff6ff;color:#16314f;border-radius:8px;padding:4px 8px}.mini-kpi:nth-child(4n+2){border-left-color:#0f766e;background:#ecfdf5}.mini-kpi:nth-child(4n+3){border-left-color:#7c3aed;background:#f5f3ff}.mini-kpi:nth-child(4n+4){border-left-color:#d97706;background:#fffbeb}
.mini-kpi small{font-size:10px;display:block;opacity:.8}.mini-kpi b{font-size:clamp(12px,1.05vw,16px);overflow-wrap:anywhere}


.el-board{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:6px;margin-bottom:2px}
.el-kpi{border:1px solid #cbd5e1;border-radius:8px;min-width:0;overflow:hidden;box-sizing:border-box;background:#f8fafc;color:#172b45;padding:0 7px 5px}
.el-shift{background:#2563eb;color:white;font-weight:700;font-size:12px;padding:4px 6px;margin:0 -7px 3px;display:flex;flex-wrap:wrap;justify-content:space-between;gap:2px}
.el-shift small{font-size:9px;font-weight:400}
.el-kpi:nth-child(2) .el-shift{background:#0f766e}
.el-kpi:nth-child(3) .el-shift{background:#7c3aed}
.el-stat{display:flex;align-items:baseline;justify-content:space-between;gap:4px;flex-wrap:wrap;padding:2px 0;font-size:11px;line-height:1.3}
.el-stat b{font-size:14px;overflow-wrap:anywhere}.el-ok{color:#15803d}.el-ng{color:#b91c1c}
.el-body{display:grid;grid-template-columns:minmax(0,0.9fr) minmax(0,1.2fr);gap:8px;align-items:start}
.defect-list{min-width:0;border-left:1px solid #cbd5e1;padding-left:7px}
.defect-head,.defect-row{display:flex;justify-content:space-between;align-items:baseline;gap:4px;font-size:10px;line-height:1.25;padding:2px 0}
.defect-head{font-weight:700;color:#123052;border-bottom:1px solid #cbd5e1}.defect-head small{font-size:9px}
.defect-row span{min-width:0;overflow-wrap:anywhere}.defect-row b{flex-shrink:0;color:#b91c1c}
@media(max-width:1050px){.el-body{grid-template-columns:1fr}.defect-list{border-left:0;padding-left:0}}
.el-title{font-size:13px;font-weight:650;margin:2px 0 4px;padding:3px 7px;border-radius:5px;background:#123052;color:white}
@media(max-width:760px){.el-board{grid-template-columns:1fr}.shift-strip{grid-template-columns:1fr}.live-head{min-height:58px;padding:6px 8px;grid-template-columns:minmax(0,1fr) auto minmax(0,1fr)}.live-logo img{height:38px;max-width:130px}.live-head strong{font-size:20px;white-space:normal;text-align:center}}

    

[data-testid=stMarkdownContainer] .shift-table-wrap{width:100%;overflow-x:auto;margin:0 0 5px}
[data-testid=stMarkdownContainer] table.shift-table{display:table;width:100%;min-width:0;table-layout:fixed;border-collapse:collapse;margin:0;font-size:10px;line-height:1.25;color:#172b45;background:#fff}
[data-testid=stMarkdownContainer] .shift-table th,[data-testid=stMarkdownContainer] .shift-table td{border:1px solid #b9c7d8;padding:3px 4px;white-space:normal;overflow-wrap:anywhere;vertical-align:middle}
[data-testid=stMarkdownContainer] .shift-table thead th{color:white;text-align:center;font-weight:700;font-size:10px}
[data-testid=stMarkdownContainer] .shift-table tbody td:nth-child(2n){text-align:right;font-weight:700}
[data-testid=stMarkdownContainer] .shift-table tbody td:nth-child(2n+1){}
[data-testid=stMarkdownContainer] .shift-table tbody tr:nth-child(even){background:#f1f5f9}
[data-testid=stMarkdownContainer] .shift-table .defect-heading th{background:#dbe6f3;color:#123052;text-align:left}
[data-testid=stMarkdownContainer] .shift-table .el-ok{color:#15803d}
[data-testid=stMarkdownContainer] .shift-table .el-ng{color:#b91c1c}

.hour-board{display:grid;gap:4px;padding-bottom:5px;min-width:0}
.hour-row{display:grid;grid-template-columns:24px repeat(8,minmax(0,1fr));gap:3px;align-items:stretch;--shift:#2563eb;--tint:#eff6ff}
.hour-b{--shift:#0f766e;--tint:#ecfdf5}.hour-c{--shift:#7c3aed;--tint:#f5f3ff}
.hour-shift{display:flex;align-items:center;justify-content:center;background:var(--shift);color:white;font-size:12px;font-weight:700;border-radius:4px}
.hour-cell{min-width:0;border:1px solid var(--shift);border-radius:4px;background:var(--tint);color:#172b45;text-align:center;overflow-wrap:anywhere}
.hour-cell small{display:block;font-size:10px;line-height:1.3;background:var(--shift);color:white;padding:2px 0}
.hour-cell b{display:block;font-size:14px;line-height:1.35;padding:3px 0}
@media(max-width:650px){.hour-row{grid-template-columns:20px repeat(8,minmax(0,1fr));gap:2px}.hour-cell small{font-size:8px}.hour-cell b{font-size:11px}}

[data-testid=stMarkdownContainer] .hour-table-wrap{overflow-x:auto;width:100%;padding-bottom:5px}
[data-testid=stMarkdownContainer] table.hour-table{display:table;width:100%;min-width:950px;table-layout:fixed;border-collapse:collapse;margin:0;font-size:11px;color:#172b45}
[data-testid=stMarkdownContainer] .hour-table th,[data-testid=stMarkdownContainer] .hour-table td{border:1px solid #b9c7d8;padding:4px 2px;text-align:center;white-space:nowrap}
[data-testid=stMarkdownContainer] .hour-table thead th{font-size:10px;font-weight:700}
[data-testid=stMarkdownContainer] .hour-table thead tr:first-child th{color:white;background:#123052}
[data-testid=stMarkdownContainer] .hour-table thead tr:first-child .shift-a{background:#2563eb}
[data-testid=stMarkdownContainer] .hour-table thead tr:first-child .shift-b{background:#0f766e}
[data-testid=stMarkdownContainer] .hour-table thead tr:first-child .shift-c{background:#7c3aed}
[data-testid=stMarkdownContainer] .hour-table th[rowspan], [data-testid=stMarkdownContainer] .hour-table tbody th{width:95px}
[data-testid=stMarkdownContainer] .hour-table tbody th{background:#e2e8f0;text-align:left;padding-left:7px}
[data-testid=stMarkdownContainer] .hour-table td{font-weight:700;font-size:12px}
[data-testid=stMarkdownContainer] .hour-table .h-0{background:#eff6ff;color:#1d4ed8}
[data-testid=stMarkdownContainer] .hour-table .h-1{background:#ecfdf5;color:#0f766e}
[data-testid=stMarkdownContainer] .hour-table .h-2{background:#f5f3ff;color:#7c3aed}

[data-testid=stMarkdownContainer] .power-wrap{width:100%;overflow-x:auto}
[data-testid=stMarkdownContainer] table.power-table{display:table;width:100%;min-width:570px;table-layout:fixed;border-collapse:collapse;margin:0;color:#172b45;font-size:11px}
[data-testid=stMarkdownContainer] .power-table th,[data-testid=stMarkdownContainer] .power-table td{border:1px solid #b9c7d8;padding:4px 5px;text-align:center;white-space:nowrap}
[data-testid=stMarkdownContainer] .power-table thead th{background:#123052;color:white}
[data-testid=stMarkdownContainer] .power-table tbody th{text-align:left;color:white}
.power-r0{background:#eff6ff}.power-r1{background:#ecfdf5}.power-r2{background:#f5f3ff}.power-r3{background:#e2e8f0;font-weight:700}
.power-r0 th{background:#2563eb}.power-r1 th{background:#0f766e}.power-r2 th{background:#7c3aed}.power-r3 th{background:#123052}
.power-total{font-weight:700}
[data-testid=stMarkdownContainer] .hour-table .shift-total{font-weight:800;border-left:2px solid #8395ab;border-right:2px solid #8395ab;background:#dbe6f3}

/* Compact shop-floor view: keep the complete overview above the fold. */
[data-testid=stMainBlockContainer] .block-container,.block-container{padding-top:.35rem!important;padding-bottom:.15rem!important}
[data-testid=stAppViewContainer] .main .block-container{padding-top:.35rem!important}
[data-testid=stMainBlockContainer] [data-testid=stVerticalBlock]{gap:.18rem}
[data-testid=stMarkdownContainer] .live-head{margin-bottom:1px;min-height:55px;padding:3px 12px 4px}
[data-testid=stMarkdownContainer] .live-logo img{height:42px}
[data-testid=stMarkdownContainer] .el-title{margin:1px 0 2px;padding:2px 7px;line-height:1.35}
[data-testid=stMarkdownContainer] .shift-table-wrap{margin-bottom:1px}
[data-testid=stMarkdownContainer] .shift-table th,[data-testid=stMarkdownContainer] .shift-table td{padding:2px 4px;line-height:1.2}
[data-testid=stMarkdownContainer] .hour-table th,[data-testid=stMarkdownContainer] .hour-table td{padding:2px 2px;line-height:1.25}
[data-testid=stMarkdownContainer] .hour-table-wrap,[data-testid=stMarkdownContainer] .mini-kpis{padding-bottom:1px}
[data-testid=stMarkdownContainer] .mini-kpi{padding:2px 7px;line-height:1.2}
@media(min-width:1000px) and (max-height:800px){
[data-testid=stMainBlockContainer] [data-testid=stVerticalBlock]{gap:0}
[data-testid=stMarkdownContainer] .live-head{min-height:44px;padding:2px 10px}
[data-testid=stMarkdownContainer] .live-logo img{height:34px}
[data-testid=stMarkdownContainer] .live-head strong{font-size:28px}
[data-testid=stMarkdownContainer] .shift-table th,[data-testid=stMarkdownContainer] .shift-table td{padding:1px 3px}
[data-testid=stMarkdownContainer] .el-title{font-size:12px;padding:1px 6px}
}
</style>""",unsafe_allow_html=True)
# Data123 V4.36
# Embed the logo so it remains visible even when only app.py is copied locally.
logo_b64="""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"""
defaults = {}
try:
    defaults = json.loads(Path(__file__).with_name("connection.local.json").read_text(encoding="utf-8"))
except (OSError, ValueError):
    pass
host=defaults.get("host","")
port=int(defaults.get("port",1433))
db=defaults.get("database","")
user=defaults.get("username","")
password=os.environ.get("DATA123_DB_PASSWORD") or defaults.get("password","")
trust=defaults.get("trust_server_certificate",False) is True
schema=defaults.get("schema","")
table=defaults.get("table","")
if not all((host,db,user,password,schema,table)):
    st.error("Local connection configuration is incomplete. Set connection.local.json and the local password before starting Data123.")
    st.stop()
PS_QUERY = r"""
$ErrorActionPreference = 'Stop'
try {
    $req = [Console]::In.ReadToEnd() | ConvertFrom-Json
    $b = New-Object System.Data.SqlClient.SqlConnectionStringBuilder
    $b['Data Source'] = $req.host + ',' + $req.port
    $b['Initial Catalog'] = $req.database
    $b['User ID'] = $req.user
    $b['Password'] = $req.password
    $b['Encrypt'] = $true
    $b['TrustServerCertificate'] = [bool]$req.trust
    $b['Connect Timeout'] = 8
    $b['Persist Security Info'] = $false
    $c = New-Object System.Data.SqlClient.SqlConnection
    $c.ConnectionString = $b.get_ConnectionString()
    try {
        $c.Open()
        $cmd = $c.CreateCommand()
        $cmd.CommandTimeout = 25
        $cmd.CommandText = $req.query
        for ($i=0; $i -lt $req.params.Count; $i++) {
            $p = $req.params[$i]
            if ($p.kind -eq 'datetime') {
                $param = $cmd.Parameters.Add('@p'+$i,[System.Data.SqlDbType]::DateTime2)
                $param.Value = [datetime]::Parse($p.value,[Globalization.CultureInfo]::InvariantCulture)
            } else {
                $param = $cmd.Parameters.Add('@p'+$i,[System.Data.SqlDbType]::NVarChar,4000)
                $param.Value = [string]$p.value
            }
        }
        $reader = $cmd.ExecuteReader()
        $rows = New-Object 'System.Collections.Generic.List[object]'
        try {
            while ($reader.Read()) {
                $row = New-Object 'object[]' $reader.FieldCount
                for ($j=0; $j -lt $reader.FieldCount; $j++) {
                    if ($reader.IsDBNull($j)) { $row[$j] = $null }
                    else {
                        $v = $reader.GetValue($j)
                        if ($v -is [datetime] -or $v -is [datetimeoffset]) { $row[$j] = $v.ToString('o') }
                        elseif ($v -is [guid]) { $row[$j] = $v.ToString() }
                        else { $row[$j] = $v }
                    }
                }
                $rows.Add($row)
            }
        } finally { $reader.Dispose(); $cmd.Dispose() }
        $out = @{ok=$true;rows=$rows.ToArray()}
    } finally { $c.Dispose() }
} catch {
    $e=$_.Exception
    while ($e.InnerException) { $e=$e.InnerException }
    $msg=$e.Message
    if ($req.password) { $msg=$msg.Replace([string]$req.password,'[redacted]') }
    $out=@{ok=$false;error=$msg}
}
[Console]::OutputEncoding = New-Object System.Text.UTF8Encoding($false)
[Console]::Write(($out | ConvertTo-Json -Depth 8 -Compress))
"""
class SqlClientCursor:
    def execute(self, query, *params):
        if not query.lstrip().upper().startswith("SELECT "):
            raise ValueError("Only SELECT queries are allowed")
        if len(params)==1 and isinstance(params[0], (list,tuple)):
            params=params[0]
        # Queries originate only from the application, with quoted identifiers.
        if query.count("?") != len(params):
            raise ValueError("SQL parameter count mismatch")
        parts=query.split("?")
        query="".join(part + (f"@p{i}" if i<len(params) else "") for i,part in enumerate(parts))
        payload={"host":host,"port":str(int(port)),"database":db,"user":user,"password":password,"trust":trust,"query":query,"params":[{"kind":"datetime" if isinstance(p,datetime) else "text","value":p.isoformat() if isinstance(p,datetime) else str(p)} for p in params]}
        result=subprocess.run(["powershell.exe","-NoProfile","-NonInteractive","-Command",PS_QUERY],input=json.dumps(payload,ensure_ascii=True),capture_output=True,encoding="utf-8",timeout=65,creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0))
        if result.returncode or not result.stdout.strip():
            raise RuntimeError("Windows SqlClient bridge failed; check PowerShell policy with IT")
        output=json.loads(result.stdout)
        if not output.get("ok"):
            raise RuntimeError(output.get("error","SQL Server connection failed"))
        self.rows=output["rows"]
        return self
    def fetchall(self): return self.rows
    def fetchmany(self,n): return self.rows[:n]
    def close(self): pass
class SqlClientConnection:
    def cursor(self): return SqlClientCursor()
    def close(self): pass
def connection(): return SqlClientConnection()
def ident(n): return "["+n.replace("]","]]")+"]"
st.sidebar.subheader("Production data")
st.sidebar.caption("Automatic MES connection | SELECT-only")
production_today=(datetime.now()-timedelta(hours=6)).date()
first_day=production_today.replace(day=1)
day=st.sidebar.date_input("Production day (select past date)",production_today,max_value=production_today,key=f"production_day_{first_day:%Y%m}")
start=datetime.combine(day,time(6))
end=start+timedelta(days=1)
auto=st.sidebar.checkbox("Auto refresh (60 seconds)",True)
show_details=st.sidebar.checkbox("Show detailed reports and exports",False)
st.sidebar.caption("Choose today or any earlier date to view historical production. Each production day runs 06:00 to 06:00; timestamps are assumed plant-local.")
@st.fragment(run_every="60s" if auto else None)
def dashboard():
    current_production_day=(datetime.now()-timedelta(hours=6)).date()
    if current_production_day.replace(day=1)!=first_day:
        st.rerun()
    try:
        with closing(connection()) as c:
            cols=c.cursor().execute("SELECT COLUMN_NAME,DATA_TYPE FROM INFORMATION_SCHEMA.COLUMNS WHERE TABLE_SCHEMA=? AND TABLE_NAME=?",schema,table).fetchall()
            lookup={n.upper():n for n,t in cols}
            types={n.upper():t for n,t in cols}
            stages={"Lamination":"LAM_DATE_IN","Sun simulator":"IV_TIME","FQC":"FQC_TIME","Pre-EL":"PRE_EL_TIME","Final EL":"EL_TIME"}
            levels={"Pre-EL":"PRE_EL_LEVEL","Final EL":"EL_LEVEL"}
            if "LOT_NUMBER" not in lookup:
                st.error("LOT_NUMBER not found"); return
            active={k:v for k,v in stages.items() if v in lookup and types[v] in ("datetime","datetime2","smalldatetime","datetimeoffset","date")}
            if not active:
                st.error("No supported timestamp columns found. Text dates need explicit parsing."); return
            defects={"Pre-EL":"PRE_EL_DEFECT","Final EL":"EL_DEFECT"}
            wanted=list(dict.fromkeys(["LOT_NUMBER",*active.values(),*levels.values(),*defects.values(),"PMAX","VOC","ISC","FF","IPM","VPM","CTM","TEMPERATURE","FQC_LEVEL"]))
            wanted=[x for x in wanted if x in lookup]
            predicates=[f"({ident(lookup[v])} >= ? AND {ident(lookup[v])} < ?)" for v in active.values()]
            q="SELECT TOP (100001) "+",".join(ident(lookup[x]) for x in wanted)+" FROM "+ident(schema)+"."+ident(table)+" WHERE "+" OR ".join(predicates)
            with closing(c.cursor()) as cur:
                cur.execute(q,[p for _ in predicates for p in (start,end)])
                rows=[tuple(row) for row in cur.fetchmany(100001)]
            if len(rows)>100000:
                st.error("Safety limit exceeded; use a narrower query or server-side aggregation."); return
        df=pd.DataFrame(rows,columns=wanted)
    except Exception as e:
        st.error("Query failed: "+type(e).__name__+" | "+str(e.args[0] if e.args else "unknown")); return
    def events(stage):
        col=active.get(stage)
        if not col: return pd.DataFrame()
        d=df.copy()
        d["_time"]=pd.to_datetime(d[col],errors="coerce")
        if getattr(d["_time"].dt,"tz",None) is not None:
            d["_time"]=d["_time"].dt.tz_convert("Asia/Kolkata").dt.tz_localize(None)
        d=d.dropna(subset=["LOT_NUMBER","_time"])
        d=d[d["LOT_NUMBER"].astype(str).str.strip().ne("")]
        d=d[(d["_time"]>=start)&(d["_time"]<end)]
        level=levels.get(stage)
        if level in d.columns:
            d=d[d[level].astype("string").str.strip().str.upper().isin(["OK","NG"])]
            d["_status_order"]=d[level].astype("string").str.strip().str.upper()
            d=d.sort_values(["_time","_status_order"]).drop_duplicates("LOT_NUMBER",keep="first").drop(columns="_status_order")
        else:
            d=d.sort_values("_time").drop_duplicates("LOT_NUMBER",keep="first")
        d["hour"]=((d["_time"]-start).dt.total_seconds()//3600).astype(int)
        d["shift"]=d["hour"].map(lambda h:"ABC"[h//8])
        return d
    data={s:events(s) for s in stages if s!="Pre-EL"}
    # User-requested estimate: use Pre-EL OK time when lamination timestamp is missing.
    # This is a proxy, not confirmation of physical lamination.
    if "Lamination" in active:
        try:
            source=ident(schema)+"."+ident(table)
            lam_col=ident(lookup[active["Lamination"]])
            pre_col=ident(lookup["PRE_EL_TIME"])
            level_col=ident(lookup["PRE_EL_LEVEL"])
            q_lam=("SELECT C.LOT_NUMBER, MIN(C."+pre_col+") FROM "+source+" C "
                   "WHERE C."+lam_col+" IS NULL "
                   "AND C."+pre_col+">=? AND C."+pre_col+"<? "
                   "AND UPPER(LTRIM(RTRIM(C."+level_col+")))='OK' "
                   "AND NULLIF(LTRIM(RTRIM(C.LOT_NUMBER)), '') IS NOT NULL "
                   "AND NOT EXISTS (SELECT 1 FROM "+source+" L "
                   "WHERE L.LOT_NUMBER=C.LOT_NUMBER AND L."+lam_col+" IS NOT NULL) "
                   "GROUP BY C.LOT_NUMBER")
            with closing(connection()) as c:
                fallback_rows=c.cursor().execute(q_lam,start,end).fetchall()
            fallback=pd.DataFrame(fallback_rows,columns=["LOT_NUMBER","_time"])
            fallback["_time"]=pd.to_datetime(fallback["_time"],errors="coerce")
            fallback=fallback.dropna(subset=["_time"])
            if getattr(fallback["_time"].dt,"tz",None) is not None:
                fallback["_time"]=fallback["_time"].dt.tz_convert("Asia/Kolkata").dt.tz_localize(None)
            fallback=fallback[(fallback["_time"]>=start)&(fallback["_time"]<end)].copy()
            fallback["hour"]=((fallback["_time"]-start).dt.total_seconds()//3600).astype(int)
            fallback["shift"]=fallback["hour"].map(lambda h:"ABC"[h//8])
            lam=data["Lamination"]
            fallback=fallback[~fallback["LOT_NUMBER"].astype(str).str.strip().isin(lam["LOT_NUMBER"].astype(str).str.strip())]
            data["Lamination"]=pd.concat([lam,fallback],ignore_index=True)
        except Exception:
            st.warning("Pre-EL OK fallback unavailable; Lam Count currently uses LAM_DATE_IN only.")


    # Count inspection attempts, not unique barcodes, for Pre-EL only.
    # TAKE_PHOTO is the observed activity carrying CUR_LEVEL OK/NG.
    pre_error=None
    try:
        q_pre=("SELECT DISTINCT TRANSACTION_KEY, LOT_NUMBER, EDIT_TIME, "
               "UPPER(LTRIM(RTRIM(CUR_LEVEL))) FROM "+ident(schema)+".[WIP_TRANSACTION] "
               "WHERE STEP_NAME='Pre_EL' AND ACTIVITY='TAKE_PHOTO' "
               "AND EDIT_TIME>=? AND EDIT_TIME<? "
               "AND UPPER(LTRIM(RTRIM(CUR_LEVEL))) IN ('OK','NG') "
               "AND NULLIF(LTRIM(RTRIM(LOT_NUMBER)), '') IS NOT NULL "
               "AND NULLIF(LTRIM(RTRIM(TRANSACTION_KEY)), '') IS NOT NULL "
               "AND (UNDO_FLAG IS NULL OR UNDO_FLAG=0)")
        with closing(connection()) as c:
            records=c.cursor().execute(q_pre,start,end).fetchall()
        pre=pd.DataFrame(records,columns=["TRANSACTION_KEY","LOT_NUMBER","_time","PRE_EL_LEVEL"])
        pre["_time"]=pd.to_datetime(pre["_time"],errors="coerce")
        pre=pre.dropna(subset=["_time"])
        if getattr(pre["_time"].dt,"tz",None) is not None:
            pre["_time"]=pre["_time"].dt.tz_convert("Asia/Kolkata").dt.tz_localize(None)
        pre=pre[(pre["_time"]>=start)&(pre["_time"]<end)]
        pre=pre.drop_duplicates()
        pre=pre.sort_values(["_time","TRANSACTION_KEY"]).copy()

        # First collapse duplicate database rows for the same transaction ID.
        # One transaction key must not point to different modules or statuses.
        key_check=pre.groupby("TRANSACTION_KEY").agg(
            lot_count=("LOT_NUMBER","nunique"),
            status_count=("PRE_EL_LEVEL","nunique")
        )
        if (
            key_check["lot_count"].gt(1).any()
            or key_check["status_count"].gt(1).any()
        ):
            raise ValueError(
                "A Pre-EL TRANSACTION_KEY has conflicting module or status values"
            )
        pre=pre.drop_duplicates(
            subset=["TRANSACTION_KEY"],
            keep="first"
        ).copy()

        # Merge L1_Pre_EL1 and L1_Pre_EL2 into one Pre-EL process.
        # Count a module once for OK and once for NG, at most, regardless
        # of repeat attempts or which of the two stations performed them.
        # Keep the earliest event for each module/status pair so its shift
        # attribution is stable and later repeats do not inflate the count.
        pre["_module_key"]=(
            pre["LOT_NUMBER"].astype("string").str.strip().str.upper()
        )
        pre=pre.sort_values(["_time","TRANSACTION_KEY"]).drop_duplicates(
            subset=["_module_key","PRE_EL_LEVEL"],
            keep="first"
        ).copy()
        pre=pre.drop(columns=["_module_key"])

        pre["hour"]=((pre["_time"]-start).dt.total_seconds()//3600).astype(int)
        pre["shift"]=pre["hour"].map(lambda h:"ABC"[h//8])
        # Historical inspection attempts and current module defect descriptions
        # are separate sources.
        data["Pre-EL"]=pre
        # Historical inspection attempts and current module defect descriptions are separate sources.
        data["Pre-EL"]=pre
    except Exception as e:
        pre_error=str(e).replace(password,"[redacted]")
        data["Pre-EL"]=pd.DataFrame()
    # Historical defect events: count each transaction once per defect type and shift.
    pre_defect_counts={}
    pre_defect_error=False
    try:
        q_def=("SELECT EDIT_TIME, TRANSACTION_KEY, LOT_NUMBER, REASON_CODE_NAME FROM "
               +ident(schema)+".[WIP_DEFECT] WHERE STEP_NAME='Pre_EL' "
               "AND EDIT_TIME>=? AND EDIT_TIME<? "
               "AND NULLIF(LTRIM(RTRIM(REASON_CODE_NAME)), '') IS NOT NULL")
        with closing(connection()) as c:
            defect_records=c.cursor().execute(q_def,start,end).fetchall()
        seen=set()
        for stamp,key,lot,name in defect_records:
            ts=pd.to_datetime(stamp,errors="coerce")
            if pd.isna(ts): continue
            if ts.tzinfo is not None:
                ts=ts.tz_convert("Asia/Kolkata").tz_localize(None)
            if not start<=ts<end: continue
            shift="ABC"[int((ts-start).total_seconds()//28800)]
            name=" ".join(str(name).split()).casefold()
            module=(" ".join(str(lot).split()).upper()
                    if pd.notna(lot) and str(lot).strip()
                    else "TX:"+str(key).strip())
            item=(module,name)
            if item in seen: continue
            seen.add(item)
            pre_defect_counts.setdefault(shift,Counter())[name]+=1
    except Exception:
        pre_defect_error=True
    fqc=data["FQC"]

    # Today UD: unique modules with FQC completed from calendar midnight to now.
    # MW uses the sum of measured PMAX for the same unique module set.
    ud_qty=0
    ud_mw=0.0
    ud_error=None
    ud_start=datetime.combine(date.today(),time(0,0))
    ud_end=datetime.now()
    try:
        if "FQC_TIME" not in lookup or "PMAX" not in lookup:
            raise ValueError("FQC_TIME or PMAX column is not available in the MES table.")
        q_ud=(
            "SELECT "+ident(lookup["LOT_NUMBER"])+","
            +ident(lookup["FQC_TIME"])+","+ident(lookup["PMAX"])
            +" FROM "+ident(schema)+"."+ident(table)
            +" WHERE "+ident(lookup["FQC_TIME"])+" >= ?"
            +" AND "+ident(lookup["FQC_TIME"])+" <= ?"
            +" AND "+ident(lookup["LOT_NUMBER"])+" IS NOT NULL"
            +" AND NULLIF(LTRIM(RTRIM("+ident(lookup["LOT_NUMBER"])+")), '') IS NOT NULL"
            +" ORDER BY "+ident(lookup["FQC_TIME"])+" DESC"
        )
        with closing(connection()) as c:
            ud_rows=c.cursor().execute(q_ud,ud_start,ud_end).fetchall()
        ud_df=pd.DataFrame(ud_rows,columns=["LOT_NUMBER","FQC_TIME","PMAX"])
        if not ud_df.empty:
            ud_df["FQC_TIME"]=pd.to_datetime(ud_df["FQC_TIME"],errors="coerce")
            if getattr(ud_df["FQC_TIME"].dt,"tz",None) is not None:
                ud_df["FQC_TIME"]=ud_df["FQC_TIME"].dt.tz_convert("Asia/Kolkata").dt.tz_localize(None)
            ud_df=ud_df.dropna(subset=["FQC_TIME"])
            ud_df=ud_df[
                (ud_df["FQC_TIME"]>=ud_start)
                &(ud_df["FQC_TIME"]<=ud_end)
            ].copy()
            ud_df["_module_key"]=ud_df["LOT_NUMBER"].astype("string").str.strip().str.upper()
            ud_df=ud_df[ud_df["_module_key"].notna() & ud_df["_module_key"].ne("")]
            ud_df=ud_df.sort_values("FQC_TIME",ascending=False).drop_duplicates(
                subset=["_module_key"],keep="first"
            )
            ud_qty=int(ud_df["_module_key"].nunique())
            ud_df["PMAX"]=pd.to_numeric(ud_df["PMAX"],errors="coerce")
            ud_mw=float(ud_df["PMAX"].fillna(0).sum())/1_000_000
    except Exception as e:
        ud_error=type(e).__name__+" | "+str(e).replace(password,"[redacted]")

    logo_markup=f'<img src="data:image/png;base64,{logo_b64}" alt="RPSG Solvanta logo">' if logo_b64 else ""
    st.markdown(f'<div class="live-head"><div class="live-logo">{logo_markup}</div><strong>Live Production Dashboard</strong><span class="header-spacer"></span></div>',unsafe_allow_html=True)
    if ud_error:
        st.warning("Today UD could not be calculated: "+ud_error)
    rej={}
    now=datetime.now()
    pre_panel, final_panel = st.columns(2, gap="small")
    panels={"Pre-EL":pre_panel,"Final EL":final_panel}
    for stage,level in levels.items():
        d=data[stage]
        if level not in d:
            panels[stage].warning("Pre-EL transaction query unavailable: "+pre_error if stage=="Pre-EL" and pre_error else stage+" inspection status or timestamp unavailable")
            continue
        status=d[level].astype("string").str.strip().str.upper()
        valid=status.isin(["OK","NG"])
        mask=status.eq("NG").fillna(False)
        rej[stage]=(mask,valid,{"NG"})
        defect_col=defects[stage]
        defect_data=d
        shift_values=[]
        shift_defects=[]
        headers=[]
        for i,(shift,timing) in enumerate([("A","06:00–14:00"),("B","14:00–22:00"),("C","22:00–06:00")]):
            pick=d["shift"].eq(shift)
            ok=int((pick&status.eq("OK").fillna(False)).sum())
            ng=int((pick&mask).sum())
            total=ok+ng
            future=now < start+timedelta(hours=i*8)
            values=["—"]*4 if future else [f"{total:,}",f"{ok:,}",f"{ng:,}",f"{100*ng/total:.2f}%" if total else "—"]
            counts=Counter()
            if not future and stage=="Pre-EL":
                counts=pre_defect_counts.get(shift,Counter())
            elif not future and defect_col in defect_data.columns and level in defect_data.columns and "shift" in defect_data.columns:
                defect_pick=defect_data["shift"].eq(shift)&defect_data[level].astype("string").str.strip().str.upper().eq("NG").fillna(False)
                for raw in defect_data.loc[defect_pick,defect_col]:
                    names=set()
                    if pd.notna(raw):
                        for entry in str(raw).split(";"):
                            name=" ".join(entry.split(":",1)[0].strip().split()).casefold()
                            if name: names.add(name)
                    counts.update(names if stage=="Pre-EL" else (names or {"unspecified"}))
            ranked=sorted(counts.items(),key=lambda item:(-item[1],item[0]))[:5]
            if not future and stage=="Pre-EL" and pre_defect_error:
                ranked=[("Defect query unavailable","—")]
            elif not future and stage!="Pre-EL" and ng and defect_col not in defect_data.columns:
                ranked=[("Defect column unavailable","—")]
            shift_values.append(values)
            shift_defects.append([(escape(name.title()),f"{qty:,}" if isinstance(qty,int) else str(qty)) for name,qty in ranked]+([("","")] if stage=="Pre-EL" and not future else [("—","—")])*(5-len(ranked)))
            headers.append(f'<th colspan="2" class="shift-{shift.lower()}">{shift} SHIFT · {timing}</th>')
        rows=[]
        metric_labels=(
            ["Total Counted","OK Counted","NG Counted","NG %"]
            if stage=="Pre-EL"
            else ["Total Tests","OK Tests","NG Tests","NG %"]
        )
        for j,label in enumerate(metric_labels):
            cls=["","el-ok","el-ng","el-ng"][j]
            rows.append("<tr>"+"".join(f'<td>{label}</td><td class="qty {cls}">{vals[j]}</td>' for vals in shift_values)+"</tr>")
        # Keep Pre-EL and Final EL tables aligned with the same empty spacer row.
        rows.append("<tr>"+('<td>&nbsp;</td><td class="qty">&nbsp;</td>'*3)+"</tr>")
        rows.append("<tr class='defect-heading'>"+("<th>Top 5 Defects</th><th>Qty</th>"*3)+"</tr>")
        for j in range(5):
            rows.append("<tr>"+"".join(f'<td>{items[j][0]}</td><td class="qty">{items[j][1]}</td>' for items in shift_defects)+"</tr>")
        # Normalize generated HTML before passing it to Streamlit Markdown.
        # This prevents indented/multiline <th> fragments from being treated
        # as Markdown code blocks and displayed literally.
        header_html=" ".join(" ".join(str(h).split()) for h in headers)
        row_html=" ".join(" ".join(str(r).split()) for r in rows)
        panel_html=(
            '<div class="el-title" style="display:flex;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap">'
            +'<span style="flex:1 1 auto">'+escape(stage+(" | Inspection attempts" if stage=="Pre-EL" else ""))+'</span>'
            +(
                (
                    '<span style="display:flex;align-items:center;justify-content:flex-end;gap:14px;flex:0 1 auto;flex-wrap:wrap">'
                    +'<span style="font-size:10px;font-weight:500;white-space:nowrap">Today UD Qty: <b style="font-size:13px">'+f'{ud_qty:,}'+'</b></span>'
                    +'<span style="font-size:10px;font-weight:500;white-space:nowrap">Today UD MW: <b style="font-size:13px">'+f'{ud_mw:.3f} MW'+'</b></span>'
                    +'</span>'
                ) if stage=="Final EL" and not ud_error else ""
            )
            +'</div>'
            +'<div class="shift-table-wrap">'
            +'<table class="shift-table">'
            +'<colgroup>'
            +'<col style="width:23%"><col style="width:10.33%">'
            +'<col style="width:23%"><col style="width:10.33%">'
            +'<col style="width:23%"><col style="width:10.33%">'
            +'</colgroup><thead><tr>'
            +header_html
            +'</tr></thead><tbody>'
            +row_html
            +'</tbody></table></div>'
        )
        panels[stage].markdown(panel_html,unsafe_allow_html=True)
    def compact(fig,height=165):
        fig.update_layout(height=height,margin=dict(l=36,r=12,t=34,b=27),font=dict(size=10),title_font_size=12,title_y=0.96,xaxis_title=None,yaxis_title=None)
        fig.update_xaxes(tickangle=0,nticks=8,automargin=True)
        fig.update_yaxes(automargin=True,gridcolor='rgba(128,145,165,.16)')
        fig.update_layout(paper_bgcolor='rgba(0,0,0,0)',plot_bgcolor='rgba(0,0,0,0)',showlegend=False)
        return fig
    hours=[f"{(i+6)%24:02d}:00" for i in range(24)]
    hourly_rows=[]
    for stage,label in [("Lamination","Lam Count"),("Sun simulator","Sun Count")]:
        d=data[stage]
        counts=d.groupby("hour").size().reindex(range(24),fill_value=0) if stage in active else None
        cells=[]
        for h in range(24):
            value="—" if counts is None or now < start+timedelta(hours=h) else f"{int(counts.loc[h]):,}"
            cells.append(f'<td class="h-{h//8}">{value}</td>')
            if h%8==7:
                first=h-7
                total="—" if counts is None or now < start+timedelta(hours=first) else f"{int(sum(counts.loc[k] for k in range(first,h+1) if now>=start+timedelta(hours=k))):,}"
                cells.append(f'<td class="h-{h//8} shift-total">{total}</td>')
        hourly_rows.append(f'<tr><th scope="row">{label}</th>'+''.join(cells)+'</tr>')
    axis=''.join(f'<th class="h-{h//8}">{(h+6)%24}-{(h+7)%24}</th>'+ (f'<th class="h-{h//8} shift-total">Total</th>' if h%8==7 else "") for h in range(24))
    st.markdown('<div class="el-title">Hourly Production | Modules (Lam: Pre-EL OK time if missing)</div><div class="hour-table-wrap"><table class="hour-table"><thead><tr><th rowspan="2">Process</th><th colspan="9" class="shift-a">A SHIFT</th><th colspan="9" class="shift-b">B SHIFT</th><th colspan="9" class="shift-c">C SHIFT</th></tr><tr>'+axis+'</tr></thead><tbody>'+''.join(hourly_rows)+'</tbody></table></div>',unsafe_allow_html=True)
    summary=[]
    def add(label,d,mask=None,denom=None):
        if "shift" not in d: return
        vals=[]
        for shift in ["A","B","C",None]:
            pick=d["shift"].eq(shift) if shift else pd.Series(True,index=d.index)
            n=int((pick&mask).sum()) if mask is not None else int(pick.sum())
            if denom is not None:
                total=int((pick&denom).sum()); vals.append(round(100*n/total,2) if total else None)
            else: vals.append(n)
        summary.append([label,*vals])
    for stage,d in data.items():
        add(stage,d)
        if stage in rej and rej[stage][2]:
            mask,valid,_=rej[stage]; add(stage+" rejection qty",d,mask); add(stage+" rejection %",d,mask,valid)
    iv=data["Sun simulator"]
    st.markdown("**Sun Simulator | Critical Parameters (Average Values)**")
    params=[p for p in ["PMAX","VOC","ISC","FF","IPM","VPM"] if p in iv]
    if params:
        iv_cards=[]
        units={"PMAX":" W","VOC":" V","ISC":" A","FF":"%","IPM":" A","VPM":" V","CTM":"","TEMPERATURE":" °C"}
        for p in params:
            iv[p]=pd.to_numeric(iv[p],errors="coerce")
            label={"PMAX":"Pmax","VOC":"Voc","ISC":"Isc","FF":"FF","IPM":"Ipm","VPM":"Vpm"}[p]
            val=(f"{iv[p].mean():.3f}" if p=="CTM" else f"{iv[p].mean():.2f}")+units[p] if iv[p].notna().any() else "N/A"
            iv_cards.append(f'<div class="mini-kpi"><small>{escape(label)}</small><b>{escape(val)}</b></div>')
        st.markdown('<div class="mini-kpis">'+''.join(iv_cards)+'</div>',unsafe_allow_html=True)
        if "PMAX" in iv:
            labels=["<600","600–605","605–610","610–615","615–620","620–625","625–630",">=630"]
            bins=pd.cut(iv["PMAX"],[-float("inf"),600,605,610,615,620,625,630,float("inf")],right=False,labels=labels)
            distribution=pd.crosstab(bins,iv["shift"]).reindex(index=labels,columns=["A","B","C"],fill_value=0)
            distribution["Total"]=distribution.sum(axis=1)
            future=[now < start+timedelta(hours=i*8) for i in range(3)]
            st.markdown('<div class="el-title">Live Power Distribution | Modules by wattage</div>',unsafe_allow_html=True)
            areas=st.columns(4,gap="small")
            # Fixed wattage colors across all four charts for easy comparison.
            watt_colors=["#b91c1c","#ea580c","#f59e0b","#eab308","#84cc16","#2563eb","#0f766e","#7c3aed"]
            for i,(shift,title) in enumerate(zip(["A","B","C","Total"],["A Shift","B Shift","C Shift","Total"])):
                counts=distribution[shift]
                pending=i<3 and future[i]
                n=int(counts.sum())
                fig=go.Figure()
                if not pending and n:
                    fig.add_trace(go.Pie(
                        labels=labels,values=counts.tolist(),sort=False,
                        direction="clockwise",hole=0,
                        marker=dict(colors=watt_colors,line=dict(color="white",width=1.5)),
                        textinfo="percent",textposition="inside",
                        insidetextorientation="horizontal",
                        texttemplate="%{percent:.1%}",
                        hovertemplate="<b>%{label} W</b><br>Modules: %{value:,}<br>Distribution: %{percent:.2%}<extra></extra>",
                        showlegend=False
                    ))
                else:
                    fig.add_trace(go.Pie(values=[1],labels=[""],hole=0,
                        marker=dict(colors=["#e2e8f0"]),textinfo="none",
                        hoverinfo="skip",showlegend=False))
                    fig.add_annotation(text="Shift not started" if pending else "No valid Pmax data",
                        x=.5,y=.5,xref="paper",yref="paper",showarrow=False,font=dict(size=11,color="#64748b"))
                fig.update_layout(height=155,margin=dict(l=5,r=5,t=24,b=2),
                    title=dict(text=title+(" · "+f"{n:,}"+" modules" if n and not pending else ""),x=.5,xanchor="center",font=dict(size=13)),
                    paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)",
                    uniformtext=dict(minsize=10,mode="hide"),
                    uirevision=f"power-pie-{day}-{shift}")
                areas[i].plotly_chart(fig,use_container_width=True,config={"displayModeBar":False},key=f"power_pie_{shift}")
            legend_html="".join(f'<span style="display:inline-flex;align-items:center;gap:4px;white-space:nowrap"><span style="width:10px;height:10px;border-radius:2px;background:{color};display:inline-block"></span>{escape(label)} W</span>' for label,color in zip(labels,watt_colors))
            st.markdown('<div style="display:flex;justify-content:center;flex-wrap:wrap;gap:3px 12px;font-size:10px;line-height:1.2;margin-bottom:1px">'+legend_html+'</div>',unsafe_allow_html=True)
    if show_details:
        with st.expander("Shift summary",expanded=False):
            st.dataframe(pd.DataFrame(summary,columns=["Parameter","A","B","C","Total"]),hide_index=True,use_container_width=True)
        with st.expander("Pre-EL A Shift | Unique Module/Status Records & Full MES Data",expanded=False):
            pre_a=data["Pre-EL"].loc[
                data["Pre-EL"].get("shift",pd.Series(index=data["Pre-EL"].index,dtype="object")).eq("A")
            ].copy() if not data["Pre-EL"].empty else pd.DataFrame()

            st.caption(
                "L1_Pre_EL1 and L1_Pre_EL2 are treated as one process. One row per module ID + "
                "status (one OK and/or one NG per module for the production day); repeated "
                "same-status inspections across either station are not counted again. The "
                "earliest matching transaction is shown with all WIP_TRANSACTION columns and "
                "the latest matching MES module record."
            )

            if pre_a.empty:
                st.info("No A-shift Pre-EL module/status records are available for this production day.")
            else:
                metric1,metric2=st.columns(2)
                metric1.metric("A-shift counted module/status records",f"{len(pre_a):,}")
                metric2.metric("Unique module serials",f"{pre_a['LOT_NUMBER'].nunique():,}")

                detail_state_key=f"pre_el_a_unique_status_detail_v2_{day:%Y%m%d}"
                if st.button(
                    "Load all A-shift records with full data",
                    key=f"load_pre_el_a_unique_status_v2_{day:%Y%m%d}"
                ):
                    try:
                        with closing(connection()) as c:
                            wt_cols=[
                                row[0] for row in c.cursor().execute(
                                    "SELECT COLUMN_NAME FROM INFORMATION_SCHEMA.COLUMNS "
                                    "WHERE TABLE_SCHEMA=? AND TABLE_NAME='WIP_TRANSACTION' "
                                    "ORDER BY ORDINAL_POSITION",
                                    schema
                                ).fetchall()
                            ]
                            mes_cols=[
                                row[0] for row in c.cursor().execute(
                                    "SELECT COLUMN_NAME FROM INFORMATION_SCHEMA.COLUMNS "
                                    "WHERE TABLE_SCHEMA=? AND TABLE_NAME=? "
                                    "ORDER BY ORDINAL_POSITION",
                                    schema,table
                                ).fetchall()
                            ]

                        if not wt_cols or not mes_cols:
                            raise ValueError("Could not read WIP_TRANSACTION or MES table column definitions.")
                        if "TRANSACTION_KEY" not in wt_cols or "LOT_NUMBER" not in wt_cols:
                            raise ValueError("WIP_TRANSACTION is missing TRANSACTION_KEY or LOT_NUMBER.")
                        if "LOT_NUMBER" not in mes_cols:
                            raise ValueError("MES table is missing LOT_NUMBER.")

                        order_col=(
                            "PRE_EL_TIME" if "PRE_EL_TIME" in mes_cols
                            else "IV_TIME" if "IV_TIME" in mes_cols
                            else "LAM_DATE_IN" if "LAM_DATE_IN" in mes_cols
                            else "LOT_NUMBER"
                        )
                        wt_select=",".join(
                            "T."+ident(col)+" AS "+ident("WT_"+col)
                            for col in wt_cols
                        )
                        mes_select=",".join(
                            "M."+ident(col)+" AS "+ident("MES_"+col)
                            for col in mes_cols
                        )
                        keys=pre_a["TRANSACTION_KEY"].astype(str).drop_duplicates().tolist()
                        detail_parts=[]

                        # Keep each SQL request below SQL Server's 2,100-parameter limit.
                        for offset in range(0,len(keys),1800):
                            batch=keys[offset:offset+1800]
                            marks=",".join("?" for _ in batch)
                            q_detail=(
                                "SELECT "+wt_select+","+mes_select+" "
                                "FROM ("
                                "SELECT T.*, ROW_NUMBER() OVER ("
                                "PARTITION BY T."+ident("TRANSACTION_KEY")+
                                " ORDER BY T."+ident("EDIT_TIME")+" DESC) AS [__rn] "
                                "FROM "+ident(schema)+".[WIP_TRANSACTION] T "
                                "WHERE T."+ident("TRANSACTION_KEY")+" IN ("+marks+")"
                                ") T "
                                "OUTER APPLY ("
                                "SELECT TOP (1) C.* FROM "+ident(schema)+"."+ident(table)+" C "
                                "WHERE C."+ident("LOT_NUMBER")+"=T."+ident("LOT_NUMBER")+" "
                                "ORDER BY C."+ident(order_col)+" DESC"
                                ") M "
                                "WHERE T.[__rn]=1"
                            )
                            with closing(connection()) as c:
                                batch_rows=c.cursor().execute(q_detail,batch).fetchall()
                            detail_parts.extend(batch_rows)

                        detail_cols=(
                            ["WT_"+col for col in wt_cols]
                            +["MES_"+col for col in mes_cols]
                        )
                        detail=pd.DataFrame(detail_parts,columns=detail_cols)

                        meta=pre_a[
                            ["TRANSACTION_KEY","_time","PRE_EL_LEVEL","hour","shift"]
                        ].copy().rename(columns={
                            "TRANSACTION_KEY":"PRE_EL_TRANSACTION_KEY",
                            "_time":"PRE_EL_EVENT_TIME",
                            "PRE_EL_LEVEL":"PRE_EL_EVENT_STATUS",
                            "hour":"PRE_EL_HOUR_INDEX",
                            "shift":"PRE_EL_SHIFT"
                        })
                        detail=detail.merge(
                            meta,
                            left_on="WT_TRANSACTION_KEY",
                            right_on="PRE_EL_TRANSACTION_KEY",
                            how="right",
                            validate="one_to_one"
                        )
                        st.session_state[detail_state_key]=detail
                        st.session_state[detail_state_key+"_error"]=None
                    except Exception as e:
                        st.session_state[detail_state_key+"_error"]=(
                            type(e).__name__+" | "+str(e).replace(password,"[redacted]")
                        )

                if st.session_state.get(detail_state_key+"_error"):
                    st.error("Unable to load A-shift detail: "+st.session_state[detail_state_key+"_error"])

                detail=st.session_state.get(detail_state_key)
                if detail is not None:
                    st.success(
                        f"Loaded {len(detail):,} unique module/status records "
                        f"using {detail['PRE_EL_TRANSACTION_KEY'].nunique():,} representative transaction IDs."
                    )
                    st.dataframe(
                        detail,
                        hide_index=True,
                        use_container_width=True,
                        height=520
                    )
                    st.download_button(
                        "Download A-shift unique module/status data (CSV)",
                        detail.to_csv(index=False).encode("utf-8-sig"),
                        f"Pre_EL_A_Shift_{day:%Y%m%d}_Unique_Module_Status.csv",
                        "text/csv",
                        key=f"download_pre_el_a_unique_status_v2_{day:%Y%m%d}"
                    )

        with st.expander("Module data | selected production day",expanded=False):
            serial=st.text_input("Filter module serial number")
            view=df[df["LOT_NUMBER"].astype(str).str.contains(serial,regex=False)] if serial else df
            st.dataframe(view,hide_index=True,use_container_width=True)
            st.download_button("Export selected data (CSV)",view.to_csv(index=False),"modules.csv","text/csv")

dashboard()
