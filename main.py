from pipeline import Pipeline

def main():
    llm = Pipeline("Qwen/Qwen3-0.6B")
    print(llm.response("Explain how to bake a cake in simple steps."))







if __name__ == "__main__":
    main()
