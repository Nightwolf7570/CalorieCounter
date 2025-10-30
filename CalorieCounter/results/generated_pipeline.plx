domain = "meal_nutrition_analysis"
description = "Analyzing meal descriptions to extract nutritional information including calories and macronutrients"
main_pipe = "process_meal_nutrition"

[concept.MealDescription]
description = """
A textual description of a meal that may include one or more food items with their quantities or portions.
"""
refines = "Text"

[concept.MealItem]
description = "A single food item from a meal with its portion size."

[concept.MealItem.structure]
name = { type = "text", description = "The name of the food item", required = true }
portion = { type = "text", description = "The portion size or quantity of the food item", required = true }

[concept.NutritionalData]
description = "Complete nutritional information for a food item including macronutrients and calories."

[concept.NutritionalData.structure]
name = { type = "text", description = "The name of the food item", required = true }
portion = { type = "text", description = "The portion size or quantity of the food item", required = true }
calories = { type = "number", description = "Total calories in the portion", required = true }
protein_g = { type = "number", description = "Protein content in grams", required = true }
carbs_g = { type = "number", description = "Carbohydrate content in grams", required = true }
fat_g = { type = "number", description = "Fat content in grams", required = true }
fiber_g = { type = "number", description = "Fiber content in grams" }

[concept.CalorieCounterResult]
description = "The complete nutritional breakdown of a meal including individual items and aggregated totals."

[concept.CalorieCounterResult.structure]
items = { type = "text", description = "List of food items with their nutritional information", required = true }
totals = { type = "text", description = "Aggregated nutritional totals for the entire meal", required = true }

[pipe.process_meal_nutrition]
type = "PipeSequence"
description = """
Main workflow that orchestrates the complete meal nutrition analysis from parsing to final output with items and totals
"""
inputs = { meal_description = "MealDescription", nutritional_data_list = "NutritionalData" }
output = "CalorieCounterResult"
steps = [
    { pipe = "parse_meal_components", result = "meal_items" },
    { pipe = "analyze_items_nutrition", result = "nutritional_data" },
    { pipe = "calculate_totals_and_format", result = "calorie_counter_result" },
]

[pipe.parse_meal_components]
type = "PipeLLM"
description = "Analyzes the meal description and extracts individual food items with their portions"
inputs = { meal_description = "MealDescription" }
output = "MealItem[]"
model = "llm_to_answer_easy_questions"
system_prompt = """
You are a food analysis assistant. Your task is to parse meal descriptions and extract structured information about individual food items and their portions.
"""
prompt = """
Analyze the following meal description and identify all individual food items with their portions:

@meal_description

Extract each food item as a separate entry with its name and portion size.
"""

[pipe.analyze_items_nutrition]
type = "PipeBatch"
description = "Processes each meal item to calculate its nutritional information"
inputs = { meal_items = "MealItem[]" }
output = "NutritionalData[]"
branch_pipe_code = "calculate_item_nutrition"
input_list_name = "meal_items"
input_item_name = "meal_item"

[pipe.calculate_item_nutrition]
type = "PipeLLM"
description = "Estimates nutritional values for a specific food item and portion"
inputs = { meal_item = "MealItem" }
output = "NutritionalData"
model = "llm_to_analyze_data"
system_prompt = """
You are a nutrition expert. Your task is to estimate the nutritional information for food items based on their name and portion size. Provide accurate nutritional data as a structured object.
"""
prompt = """
Estimate the complete nutritional information for the following food item:

Food item name: $meal_item.name
Portion size: $meal_item.portion

Provide the nutritional data including calories and macronutrients (protein, carbohydrates, fat, and fiber) for this specific portion.
"""

[pipe.calculate_totals_and_format]
type = "PipeLLM"
description = "Aggregates all nutritional data, calculates totals, and formats as final JSON output"
inputs = { nutritional_data_list = "NutritionalData[]" }
output = "CalorieCounterResult"
model = "llm_to_analyze_data"
system_prompt = """
You are a nutritional data aggregation assistant. Your task is to analyze a list of nutritional information for individual food items, calculate the total nutritional values across all items, and produce a structured output.
"""
prompt = """
Given the following nutritional data for individual meal items:

@nutritional_data_list

Calculate the total nutritional values across all items (sum of calories, protein, carbs, fat, and fiber) and produce a structured result that includes both the individual items and the aggregated totals.
"""
