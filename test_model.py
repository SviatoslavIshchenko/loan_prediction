from predictor.ml_service import model, features, threshold

print("Model loaded successfully!")

print("\nModel type:")
print(type(model))

print("\nNumber of predictors:")
print(len(features))

print("\nPredictor list:")
for i, feature in enumerate(features, start=1):
    print(f"{i}. {feature}")

print("\nClassification threshold:")
print(threshold)

print("\nPipeline steps:")
print(model.named_steps.keys())
