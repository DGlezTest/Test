class CreateBugReports < ActiveRecord::Migration[8.1]
  def change
    create_table :bug_reports do |t|
      t.string :project
      t.string :module_name
      t.string :severity
      t.string :title
      t.string :url
      t.text :steps_to_reproduce
      t.text :actual_result
      t.text :expected_result
      t.string :environment
      t.string :status

      t.timestamps
    end
  end
end
