import deepagents
import inspect

print(f"Deep Agents version: {deepagents.__version__}")
print("\nClasses in deepagents:")
for name, obj in inspect.getmembers(deepagents):
    if inspect.isclass(obj):
        print(f"- {name}")

try:
    from deepagents import DeepAgent
    print("\nMethods in DeepAgent:")
    for name, obj in inspect.getmembers(DeepAgent):
        if not name.startswith("_"):
            print(f"- {name}")
except ImportError as e:
    print(f"\nCould not import DeepAgent: {e}")
