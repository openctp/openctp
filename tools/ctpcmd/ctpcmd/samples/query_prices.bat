ctpprice.exe --channel SimNow-7x24 query ag2701,fu2701,CFFEX.IF2612,DCE.i2701 | jq ".data[] | {InstrumentID,LastPrice,UpdateTime,TradingDay}"

pause
