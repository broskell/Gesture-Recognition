# 01. Project Overview

## Context & Objectives

HandGesture Studio is a production-quality, offline-first desktop application designed to demonstrate the fundamentals of computer vision and spatial geometry in real-time hand gesture recognition.

In modern application design, developers frequently rely on cloud-hosted neural network APIs for image recognition. While convenient, this approach introduces latency, privacy risks, usage fees, and a hard dependency on active internet connectivity. 

This project demonstrates that **complex real-time interaction can run entirely offline on standard client hardware** using lightweight edge-computing frameworks (MediaPipe) coupled with simple, explainable mathematical classifiers.

---

## Architectural Principles

The codebase is built around several software engineering best practices:

1. **Separation of Concerns:** 
   - MediaPipe handles raw image-to-coordinate inference.
   - Mathematics translates raw coordinates into invariant angles and states.
   - Config file determines what these features mean.
   - Drawing engine handles rendering.
   - GUI displays output.
   - None of these systems directly depend on the inner workings of the others.

2. **Extensibility (Open-Closed Principle):**
   - The application is closed for modification but open for extension.
   - Adding a new hand gesture does not require rewriting parts of the classifier or changing any Python code. Instead, a user adds a declarative config in `models/gestures.yaml`.

3. **Explainability & Educational Value:**
   - Neural network black boxes are difficult for beginners to understand.
   - By using a rule-based classifier, the program can print the exact reason *why* it made a decision (e.g. "Thumb open, index bent, middle bent, etc."). This "Explain Mode" demystifies computer vision.

---

## Targeted Audience
- **Students & Hobbyists:** Learn how landmark-based geometry (trigonometry, vectors, normalization) operates in real-time.
- **Recruiters & Engineers:** View a demonstration of clean, decoupled Python project architecture.
- **Researchers:** Record coordinates directly to JSON datasets for custom machine learning modeling.
