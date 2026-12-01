
import json
import time
from pathlib import Path
from pipeline import Pipeline


def read_jsonl(file_path):
    with open(file_path, "r", encoding="utf-8") as file:
        return [
            json.loads(line)
            for line in file
            if line.strip()
        ]

def main():
    # Various model sizes by billions of parameters
    modelSizes = {
        0.6: "Qwen/Qwen3-0.6B",
        1.7: "Qwen/Qwen3-1.7B",
        4: "Qwen/Qwen3-4B",
        8: "Qwen/Qwen3-8B",
        14: "Qwen/Qwen3-14B",
        32: "Qwen/Qwen3-32B",
    }
    
    configuration = {
        "model": modelSizes[4], # Index: many billions of parameters the model has
        "maximum tokens": 1024,
        "temperature": 0.0,
    }

    base_dir = Path(__file__).resolve().parent

    data = read_jsonl(base_dir / "data/dummy/prompts.jsonl")[:5]

    output_dir = base_dir / "outputs"
    output_dir.mkdir(exist_ok=True)

    model_name = configuration["model"].split("/")[-1]
    output_path = output_dir / f"{model_name}_responses.jsonl"

    llm = Pipeline(
        configuration["model"],
        configuration["maximum tokens"],
        configuration["temperature"],
    )

    start_time = time.perf_counter()

    with open(output_path, "w", encoding="utf-8") as file:
        for i, result in enumerate(llm.respond(data), start=1):

            file.write(json.dumps(result, ensure_ascii=False) + "\n")
            file.flush()

            print(f"[{i}/{len(data)}] {result['prompt_id']}")
            print(result["response"])
            print("-" * 60)

    elapsed = time.perf_counter() - start_time

    print(f"Completed {len(data)} prompts.")
    print(f"Total inference time: {elapsed:.2f} seconds")
    print(f"Average time per prompt: {elapsed / len(data):.2f} seconds")
    print(f"Results saved to: {output_path}")


if __name__ == "__main__":
    main()
