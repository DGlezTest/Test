class BugReport < ApplicationRecord
  # Asociación para la evidencia (archivos)
  has_one_attached :evidence

  # Validaciones para cumplir el estándar de Test IO
  validates :severity, :title, :url, :steps_to_reproduce, :actual_result, :expected_result, :environment, presence: true
end
