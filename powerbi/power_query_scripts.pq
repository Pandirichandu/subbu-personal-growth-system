// =============================================================================
// POWER QUERY (M) SCRIPTS — LIFETIME PERSONAL GROWTH TRACKER
// Paste into Power BI Desktop: Home -> Transform data -> New Source -> Blank Query
//   -> Home -> Advanced Editor
//
// Update the folder path below if you move the Lifetime_Growth_Tracker folder.
// =============================================================================

// -----------------------------------------------------------------------------
// OPTION A (RECOMMENDED): CSV FOLDER SOURCE (Used with Quick_Tracker_App.html)
// -----------------------------------------------------------------------------

// Query 1: Dim_Calendar
let
    BaseFolder = "E:\PROJECTS\SUBHU\data\",
    Source = Csv.Document(File.Contents(BaseFolder & "calendar_2027_2036.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Promoted, {
        {"Date", type date},
        {"Year", Int64.Type},
        {"Quarter", Int64.Type},
        {"QuarterLabel", type text},
        {"Month", Int64.Type},
        {"MonthName", type text},
        {"MonthShort", type text},
        {"YearMonth", type text},
        {"YearMonthSort", Int64.Type},
        {"ISOWeek", Int64.Type},
        {"DayOfMonth", Int64.Type},
        {"DayOfWeekNum", Int64.Type},
        {"DayName", type text},
        {"DayShort", type text},
        {"IsWeekend", type text},
        {"DayOfYear", Int64.Type}
    })
in
    Typed


// Query 2: Dim_Activities
let
    BaseFolder = "E:\PROJECTS\SUBHU\data\",
    Source = Csv.Document(File.Contents(BaseFolder & "activities_config.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Promoted, {
        {"ActivityID", type text},
        {"ActivityName", type text},
        {"Category", type text},
        {"Group", type text},
        {"TargetValue", type number},
        {"Unit", type text},
        {"RuleType", type text},
        {"Active", type text},
        {"SortOrder", Int64.Type},
        {"RuleDescription", type text},
        {"MotivationNote", type text}
    })
in
    Typed


// Query 3: Fact_DailyLog
// TIP: To preview charts BEFORE Jan 1, 2027, temporarily replace
//      "daily_log_fact.csv" with "sample_demo_2027_2028.csv" below!
let
    BaseFolder = "E:\PROJECTS\SUBHU\data\",
    Source = Csv.Document(File.Contents(BaseFolder & "daily_log_fact.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Promoted, {
        {"LogID", type text},
        {"Date", type date},
        {"ActivityID", type text},
        {"ActivityName", type text},
        {"TargetValue", type number},
        {"Unit", type text},
        {"RuleType", type text},
        {"DoneCheck", type text},
        {"ActualValue", type number},
        {"RuleMet", type text},
        {"Score", Int64.Type},
        {"Notes", type text},
        {"UpdatedAt", type datetime}
    }),
    // Keep only non-blank date rows
    Filtered = Table.SelectRows(Typed, each [Date] <> null)
in
    Filtered


// -----------------------------------------------------------------------------
// OPTION B: DIRECT EXCEL WORKBOOK SOURCE (Lifetime_Growth_Tracker.xlsx)
// Automatically unpivots the wide DAILY_TRACKER sheet into Star Schema!
// -----------------------------------------------------------------------------

// Query B1: Fact_DailyLog_FromExcel
let
    ExcelPath = "E:\PROJECTS\SUBHU\Lifetime_Growth_Tracker.xlsx",
    Workbook = Excel.Workbook(File.Contents(ExcelPath), null, true),
    Raw = Workbook{[Item="DAILY_TRACKER",Kind="Sheet"]}[Data],
    // Remove banner rows 1-3, promote row 4 (Activity Names)
    SkipTop = Table.Skip(Raw, 3),
    Promoted = Table.PromoteHeaders(SkipTop, [PromoteAllScalars=true]),
    // Remove Rule row (was row 5 in Excel)
    DropRuleRow = Table.Skip(Promoted, 1),
    // Keep Date + 10 habit columns (D:M)
    KeepCols = Table.SelectColumns(DropRuleRow, List.FirstN(Table.ColumnNames(DropRuleRow), 13)),
    RemoveExtra = Table.RemoveColumns(KeepCols, {Table.ColumnNames(KeepCols){1}, Table.ColumnNames(KeepCols){2}}),
    RenamedDate = Table.RenameColumns(RemoveExtra, {{Table.ColumnNames(RemoveExtra){0}, "Date"}}),
    TypedDate = Table.TransformColumnTypes(RenamedDate, {{"Date", type date}}),
    // Unpivot all habit columns into normalized rows
    Unpivoted = Table.UnpivotOtherColumns(TypedDate, {"Date"}, "ActivityName", "DoneCheck"),
    OnlyLogged = Table.SelectRows(Unpivoted, each [DoneCheck] <> null and Text.Trim(Text.From([DoneCheck])) <> ""),
    AddScore = Table.AddColumn(OnlyLogged, "Score", each if Text.Upper(Text.Trim([DoneCheck])) = "YES" then 1 else 0, Int64.Type),
    AddRuleMet = Table.AddColumn(AddScore, "RuleMet", each if [Score] = 1 then "Yes" else "No", type text)
in
    AddRuleMet
