"""
Evaluator for the function minimization example
"""

import importlib.util
import numpy as np
import time
import concurrent.futures
import traceback
from openevolve.evaluation_result import EvaluationResult

def run_with_timeout(func, args=(), kwargs={}, timeout_seconds=5):
    """Run a function with a timeout using concurrent.futures"""
    with concurrent.futures.ThreadPoolExecutor(max_workers=1) as executor:
        future = executor.submit(func, *args, **kwargs)
        try:
            result = future.result(timeout=timeout_seconds)
            return result
        except concurrent.futures.TimeoutError:
            raise TimeoutError(f"Function timed out after {timeout_seconds} seconds")

def safe_float(value):
    """Convert a value to float safely"""
    try:
        return float(value)
    except (TypeError, ValueError):
        print(f"Warning: Could not convert {value} to float")
        return 0.0

def evaluate(program_path):
    """
    Evaluate the program by running it multiple times and checking how close
    it gets to the known global minimum.
    """
    GLOBAL_MIN_X = -1.704
    GLOBAL_MIN_Y = 0.678
    GLOBAL_MIN_VALUE = -1.519

    try:
        spec = importlib.util.spec_from_file_location("program", program_path)
        program = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(program)

        if not hasattr(program, "run_search"):
            return EvaluationResult(
                metrics={
                    "value_score": 0.0,
                    "distance_score": 0.0,
                    "reliability_score": 0.0,
                    "combined_score": 0.0,
                    "error": "Missing run_search function",
                },
                artifacts={"error_type": "MissingFunction"}
            )

        num_trials = 10
        x_values = []
        y_values = []
        values = []
        distances = []
        success_count = 0

        for trial in range(num_trials):
            try:
                start_time = time.time()
                result = run_with_timeout(program.run_search, timeout_seconds=5)

                if isinstance(result, tuple):
                    if len(result) == 3:
                        x, y, value = result
                    elif len(result) == 2:
                        x, y = result
                        value = np.sin(x) * np.cos(y) + np.sin(x * y) + (x**2 + y**2) / 20
                    else:
                        continue
                else:
                    continue

                x = safe_float(x)
                y = safe_float(y)
                value = safe_float(value)

                if np.isnan(x) or np.isnan(y) or np.isnan(value):
                    continue
                if np.isinf(x) or np.isinf(y) or np.isinf(value):
                    continue

                x_diff = x - GLOBAL_MIN_X
                y_diff = y - GLOBAL_MIN_Y
                distance_to_global = np.sqrt(x_diff**2 + y_diff**2)

                x_values.append(x)
                y_values.append(y)
                values.append(value)
                distances.append(distance_to_global)
                success_count += 1

            except Exception as e:
                print(f"Trial {trial}: Error - {str(e)}")
                continue

        if success_count == 0:
            return EvaluationResult(
                metrics={
                    "value_score": 0.0,
                    "distance_score": 0.0,
                    "reliability_score": 0.0,
                    "combined_score": 0.0,
                    "error": "All trials failed",
                },
                artifacts={"error_type": "AllTrialsFailed"}
            )

        avg_value = float(np.mean(values))
        avg_distance = float(np.mean(distances))

        value_score = float(1.0 / (1.0 + abs(avg_value - GLOBAL_MIN_VALUE)))
        distance_score = float(1.0 / (1.0 + avg_distance))
        reliability_score = float(success_count / num_trials)

        if avg_distance < 0.5:
            quality_multiplier = 1.5
        elif avg_distance < 1.5:
            quality_multiplier = 1.2
        elif avg_distance < 3.0:
            quality_multiplier = 1.0
        else:
            quality_multiplier = 0.7

        base_score = 0.5 * value_score + 0.3 * distance_score + 0.2 * reliability_score
        combined_score = float(base_score * quality_multiplier)

        return EvaluationResult(
            metrics={
                "value_score": value_score,
                "distance_score": distance_score,
                "reliability_score": reliability_score,
                "combined_score": combined_score,
            },
            artifacts={
                "avg_distance_to_global": f"{avg_distance:.4f}",
                "success_rate": f"{reliability_score:.2%}"
            }
        )
    except Exception as e:
        print(f"Evaluation failed: {str(e)}")
        return EvaluationResult(
            metrics={
                "value_score": 0.0,
                "distance_score": 0.0,
                "reliability_score": 0.0,
                "combined_score": 0.0,
                "error": str(e),
            },
            artifacts={"error_type": type(e).__name__}
        )
