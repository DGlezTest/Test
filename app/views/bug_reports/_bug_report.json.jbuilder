json.extract! bug_report, :id, :project, :module_name, :severity, :title, :url, :steps_to_reproduce, :actual_result, :expected_result, :environment, :status, :created_at, :updated_at
json.url bug_report_url(bug_report, format: :json)
