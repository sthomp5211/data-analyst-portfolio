let
    Source = Csv.Document(File.Contents(PortfolioCsv), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Typed = Table.TransformColumnTypes(Headers, {
        {"state", type text}, {"month", type date}, {"expansion", type text},
        {"version", type text}, {"final_report", type text}, {"applications", Int64.Type},
        {"application_note", type text}, {"determinations", Int64.Type}, {"determination_note", type text},
        {"enrollment", Int64.Type}, {"enrollment_note", type text},
        {"enrollment_change", Int64.Type}, {"enrollment_index", type number}
    }, "en-US")
in
    Typed
