class BugReportsController < ApplicationController
  before_action :set_bug_report, only: %i[ show edit update destroy ]

  # GET /bug_reports or /bug_reports.json
  def index
    @bug_reports = BugReport.all
  end

  # GET /bug_reports/1 or /bug_reports/1.json
  def show
  end

  # GET /bug_reports/new
  def new
    @bug_report = BugReport.new
  end

  # GET /bug_reports/1/edit
  def edit
  end

  # POST /bug_reports or /bug_reports.json
  def create
    @bug_report = BugReport.new(bug_report_params)

    respond_to do |format|
      if @bug_report.save
        format.html { redirect_to @bug_report, notice: "Bug report was successfully created." }
        format.json { render :show, status: :created, location: @bug_report }
      else
        format.html { render :new, status: :unprocessable_content }
        format.json { render json: @bug_report.errors, status: :unprocessable_content }
      end
    end
  end

  # PATCH/PUT /bug_reports/1 or /bug_reports/1.json
  def update
    respond_to do |format|
      if @bug_report.update(bug_report_params)
        format.html { redirect_to @bug_report, notice: "Bug report was successfully updated.", status: :see_other }
        format.json { render :show, status: :ok, location: @bug_report }
      else
        format.html { render :edit, status: :unprocessable_content }
        format.json { render json: @bug_report.errors, status: :unprocessable_content }
      end
    end
  end

  # DELETE /bug_reports/1 or /bug_reports/1.json
  def destroy
    @bug_report.destroy!

    respond_to do |format|
      format.html { redirect_to bug_reports_path, notice: "Bug report was successfully destroyed.", status: :see_other }
      format.json { head :no_content }
    end
  end

  private
    # Use callbacks to share common setup or constraints between actions.
    def set_bug_report
      @bug_report = BugReport.find(params.expect(:id))
    end

    # Only allow a list of trusted parameters through.
    def bug_report_params
      params.expect(bug_report: [ :project, :module_name, :severity, :title, :url, :steps_to_reproduce, :actual_result, :expected_result, :environment, :status ])
    end

     def bug_report_params
      params.require(:bug_report).permit(:project, :module_name, :severity, :title, :url, :steps_to_reproduce, :actual_result, :expected_result, :environment, :status, :evidence)
    end
end
