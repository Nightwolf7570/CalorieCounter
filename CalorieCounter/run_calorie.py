import asyncio
from pipelex.pipelex import Pipelex
from pipelex.pipeline.execute import execute_pipeline

async def main():
    Pipelex.make()  # loads .plx files under .pipelex/workflows
    meal_text = "2 scrambled eggs, 1 slice wheat toast with butter, 8 oz orange juice"
    result = await execute_pipeline(
        pipe_code="process_meal_nutrition",  # <-- use the main sequence name
        inputs={
            "meal_description": {
                "concept": "MealDescription",
                "content": meal_text,
            }
        },
    )
    print(result.main_stuff_as_str)  # JSON string

if __name__ == "__main__":
    asyncio.run(main())
