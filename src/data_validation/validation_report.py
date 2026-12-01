def render_report(results):
    lines = [
        "# Data quality summary",
        "",
        "Warnings flag records for review. Rows with errors are excluded from valid records.",
        "Record 1 is the CSV header. Record numbers count logical CSV records.",
        "",
        "| Dataset | Records read | Valid | Rejected | Errors | Warnings |",
        "| --- | ---: | ---: | ---: | ---: | ---: |",
    ]
    results = tuple(results)
    for result in results:
        errors = sum(issue.severity == "error" for issue in result.issues)
        warnings = len(result.issues) - errors
        valid = len(result.valid_records)
        lines.append(
            f"| {result.dataset} | {result.total_records} | {valid} | "
            f"{result.total_records - valid} | {errors} | {warnings} |"
        )
    for result in results:
        lines.extend(("", f"## {result.dataset}", ""))
        for issue in result.issues:
            location = "File" if issue.row is None else f"Record {issue.row}"
            lines.append(f"- **{issue.severity.title()}** · {location} · {issue.column} · {issue.message}")
        if not result.issues:
            lines.append("No issues found.")
    return "\n".join(lines) + "\n"
