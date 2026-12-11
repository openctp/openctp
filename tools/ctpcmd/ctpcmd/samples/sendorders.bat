:: Batch order sample using ctporder

:: UTF8
chcp 65001

:: Environments settings
set CTPCMD_CHANNEL=SimNow-7x24
set CTPCMD_USER=xxx
set CTPCMD_PASSWORD=xxx

:: Send orders
ctporder buy open 1 share of SHFE.ag2701 at 10000
ctporder buy open 2 share of SHFE.ag2701 at 10100
ctporder sell open 3 share of SHFE.ag2701 at 10300

pause
