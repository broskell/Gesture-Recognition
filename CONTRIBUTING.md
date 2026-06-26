# Contributing to HandGesture Studio

We welcome open-source contributions to HandGesture Studio! To contribute, follow these guidelines:

## Code Guidelines
- **PEP 8**: Ensure your code conforms to the PEP 8 style guide.
- **Type Hints**: Use type annotations for all variables, function arguments, and return types.
- **Docstrings**: Provide Google-style docstrings for all classes and public functions.
- **Offline First**: Avoid adding dependencies that require active internet connections or make calls to cloud APIs.

## How to Add New Gestures
Instead of writing Python code, add new gestures to `models/gestures.yaml`. Read [06_Adding_New_Gestures.md](docs/06_Adding_New_Gestures.md) for a detailed tutorial.

## Submitting Pull Requests
1. Fork the repository.
2. Create a feature branch (`git checkout -b feature/my-new-gesture`).
3. Add unit tests for new utility or logic functions.
4. Verify all tests pass:
   ```bash
   python -m unittest discover -s tests
   ```
5. Commit your changes and open a Pull Request.
