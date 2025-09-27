"""
Benchmark tests for Insider Trading Application
"""
import os
import json
import pytest
import pandas as pd
import numpy as np
from datetime import datetime

from data_collection import (
    collect_all_metrics,
    collect_metrics_by_signal_type,
    collect_metrics_by_confidence
)
from visualization import (
    create_radar_chart,
    create_bar_chart,
    create_heatmap,
    create_network_diagram,
    create_comparison_table,
    save_visualizations
)

# Output directory for benchmark results
BENCHMARK_OUTPUT_DIR = os.path.join(os.path.dirname(__file__), '../../benchmark_results')

class TestBenchmark:
    """Benchmark tests for Insider Trading Application"""
    
    def test_signal_accuracy(self, historical_signals, benchmark_data):
        """Test signal accuracy compared to competitors"""
        # Calculate our app's signal accuracy
        accuracy = collect_all_metrics(historical_signals)["signal_accuracy"]
        
        # Update benchmark data
        benchmark_data["our_app"]["signal_accuracy"] = accuracy
        
        # Compare with competitors
        competitors_avg = np.mean([
            comp["signal_accuracy"] 
            for comp in benchmark_data["competitors"].values()
        ])
        
        # Assert our accuracy is competitive
        assert accuracy >= competitors_avg * 0.9, \
            f"Our signal accuracy ({accuracy:.2f}%) is below 90% of competitors' average ({competitors_avg:.2f}%)"
        
        print(f"\nSignal Accuracy: {accuracy:.2f}% (Competitors Avg: {competitors_avg:.2f}%)")
    
    def test_average_return(self, historical_signals, benchmark_data):
        """Test average return compared to competitors"""
        # Calculate our app's average return
        avg_return = collect_all_metrics(historical_signals)["average_return"]
        
        # Update benchmark data
        benchmark_data["our_app"]["average_return"] = avg_return
        
        # Compare with competitors
        competitors_avg = np.mean([
            comp["average_return"] 
            for comp in benchmark_data["competitors"].values()
        ])
        
        # Assert our return is competitive
        assert avg_return >= competitors_avg * 0.9, \
            f"Our average return ({avg_return:.2f}%) is below 90% of competitors' average ({competitors_avg:.2f}%)"
        
        print(f"\nAverage Return: {avg_return:.2f}% (Competitors Avg: {competitors_avg:.2f}%)")
    
    def test_risk_adjusted_return(self, historical_signals, benchmark_data):
        """Test risk-adjusted return compared to competitors"""
        # Calculate our app's risk-adjusted return
        risk_adj_return = collect_all_metrics(historical_signals)["risk_adjusted_return"]
        
        # Update benchmark data
        benchmark_data["our_app"]["risk_adjusted_return"] = risk_adj_return
        
        # Compare with competitors
        competitors_avg = np.mean([
            comp["risk_adjusted_return"] 
            for comp in benchmark_data["competitors"].values()
        ])
        
        # Assert our risk-adjusted return is competitive
        assert risk_adj_return >= competitors_avg * 0.9, \
            f"Our risk-adjusted return ({risk_adj_return:.2f}) is below 90% of competitors' average ({competitors_avg:.2f})"
        
        print(f"\nRisk-Adjusted Return: {risk_adj_return:.2f} (Competitors Avg: {competitors_avg:.2f})")
    
    def test_api_response_time(self, historical_signals, benchmark_data):
        """Test API response time compared to competitors"""
        # Calculate our app's API response time
        response_time = collect_all_metrics(historical_signals)["api_response_time"]
        
        # Update benchmark data
        benchmark_data["our_app"]["api_response_time"] = response_time
        
        # Compare with competitors
        competitors_avg = np.mean([
            comp["api_response_time"] 
            for comp in benchmark_data["competitors"].values()
        ])
        
        # Assert our API response time is competitive (lower is better)
        assert response_time <= competitors_avg * 1.1, \
            f"Our API response time ({response_time:.2f}ms) is above 110% of competitors' average ({competitors_avg:.2f}ms)"
        
        print(f"\nAPI Response Time: {response_time:.2f}ms (Competitors Avg: {competitors_avg:.2f}ms)")
    
    def test_win_loss_ratio(self, historical_signals, benchmark_data):
        """Test win/loss ratio compared to competitors"""
        # Calculate our app's win/loss ratio
        win_loss_ratio = collect_all_metrics(historical_signals)["win_loss_ratio"]
        
        # Update benchmark data
        benchmark_data["our_app"]["win_loss_ratio"] = win_loss_ratio
        
        # Compare with competitors
        competitors_avg = np.mean([
            comp["win_loss_ratio"] 
            for comp in benchmark_data["competitors"].values()
        ])
        
        # Assert our win/loss ratio is competitive
        assert win_loss_ratio >= competitors_avg * 0.9, \
            f"Our win/loss ratio ({win_loss_ratio:.2f}) is below 90% of competitors' average ({competitors_avg:.2f})"
        
        print(f"\nWin/Loss Ratio: {win_loss_ratio:.2f} (Competitors Avg: {competitors_avg:.2f})")
    
    def test_max_drawdown(self, historical_signals, benchmark_data):
        """Test maximum drawdown compared to competitors"""
        # Calculate our app's maximum drawdown
        max_drawdown = collect_all_metrics(historical_signals)["max_drawdown"]
        
        # Update benchmark data
        benchmark_data["our_app"]["max_drawdown"] = max_drawdown
        
        # Compare with competitors
        competitors_avg = np.mean([
            comp["max_drawdown"] 
            for comp in benchmark_data["competitors"].values()
        ])
        
        # Assert our maximum drawdown is competitive (lower is better)
        assert max_drawdown <= competitors_avg * 1.1, \
            f"Our maximum drawdown ({max_drawdown:.2f}%) is above 110% of competitors' average ({competitors_avg:.2f}%)"
        
        print(f"\nMaximum Drawdown: {max_drawdown:.2f}% (Competitors Avg: {competitors_avg:.2f}%)")
    
    def test_signal_latency(self, historical_signals, benchmark_data):
        """Test signal latency compared to competitors"""
        # Calculate our app's signal latency
        latency = collect_all_metrics(historical_signals)["signal_latency"]
        
        # Update benchmark data
        benchmark_data["our_app"]["signal_latency"] = latency
        
        # Compare with competitors
        competitors_avg = np.mean([
            comp["signal_latency"] 
            for comp in benchmark_data["competitors"].values()
        ])
        
        # Assert our signal latency is competitive (lower is better)
        assert latency <= competitors_avg * 1.1, \
            f"Our signal latency ({latency:.2f}min) is above 110% of competitors' average ({competitors_avg:.2f}min)"
        
        print(f"\nSignal Latency: {latency:.2f}min (Competitors Avg: {competitors_avg:.2f}min)")
    
    def test_metrics_by_signal_type(self, historical_signals):
        """Test metrics broken down by signal type"""
        # Calculate metrics by signal type
        metrics_by_type = collect_metrics_by_signal_type(historical_signals)
        
        # Assert we have metrics for each signal type
        signal_types = historical_signals['signal_type'].unique()
        for signal_type in signal_types:
            assert signal_type in metrics_by_type, f"Missing metrics for signal type: {signal_type}"
        
        # Print metrics by signal type
        print("\nMetrics by Signal Type:")
        for signal_type, metrics in metrics_by_type.items():
            print(f"  {signal_type}:")
            for metric, value in metrics.items():
                print(f"    {metric}: {value:.2f}")
    
    def test_metrics_by_confidence(self, historical_signals):
        """Test metrics broken down by confidence level"""
        # Calculate metrics by confidence level
        metrics_by_confidence = collect_metrics_by_confidence(historical_signals)
        
        # Assert we have metrics for each confidence level
        assert len(metrics_by_confidence) > 0, "No metrics by confidence level"
        
        # Print metrics by confidence level
        print("\nMetrics by Confidence Level:")
        for confidence, metrics in metrics_by_confidence.items():
            print(f"  {confidence}:")
            for metric, value in metrics.items():
                if isinstance(value, (int, float)):
                    print(f"    {metric}: {value:.2f}")
                else:
                    print(f"    {metric}: {value}")
    
    @pytest.mark.parametrize("metric", [
        "signal_accuracy", "average_return", "risk_adjusted_return", 
        "win_loss_ratio", "max_drawdown", "signal_latency", "api_response_time"
    ])
    def test_individual_metrics(self, historical_signals, benchmark_data, metric):
        """Test individual metrics compared to each competitor"""
        # Calculate our app's metric
        metrics = collect_all_metrics(historical_signals)
        our_value = metrics[metric]
        
        # Update benchmark data
        benchmark_data["our_app"][metric] = our_value
        
        # Compare with each competitor
        print(f"\n{metric.replace('_', ' ').title()} Comparison:")
        print(f"  Our App: {our_value:.2f}")
        
        for competitor, comp_data in benchmark_data["competitors"].items():
            comp_value = comp_data[metric]
            print(f"  {competitor}: {comp_value:.2f}")
            
            # Determine if our value is better
            if benchmark_data["metrics"][metric]["higher_is_better"]:
                is_better = our_value >= comp_value
            else:
                is_better = our_value <= comp_value
            
            print(f"    Our app is {'better' if is_better else 'worse'}")
    
    def test_generate_benchmark_report(self, historical_signals, benchmark_data):
        """Generate comprehensive benchmark report"""
        # Create output directory if it doesn't exist
        os.makedirs(BENCHMARK_OUTPUT_DIR, exist_ok=True)
        
        # Calculate all metrics for our app
        our_metrics = collect_all_metrics(historical_signals)
        
        # Update benchmark data
        for metric, value in our_metrics.items():
            benchmark_data["our_app"][metric] = value
        
        # Calculate metrics by signal type
        metrics_by_type = collect_metrics_by_signal_type(historical_signals)
        
        # Prepare data for visualizations
        metrics_data = {
            "Insider Trading App": benchmark_data["our_app"]
        }
        metrics_data.update(benchmark_data["competitors"])
        
        # Our app features
        our_app_features = {
            "api_available": True,
            "insider_trading": True,
            "risk_management": True
        }
        
        # Save visualizations
        from conftest import COMPETITORS
        visualization_paths = save_visualizations(
            BENCHMARK_OUTPUT_DIR,
            metrics_data,
            benchmark_data["metrics"],
            metrics_by_type,
            COMPETITORS,
            our_app_features
        )
        
        # Create benchmark report
        report = {
            "timestamp": datetime.now().isoformat(),
            "our_app": benchmark_data["our_app"],
            "competitors": benchmark_data["competitors"],
            "metrics_by_type": metrics_by_type,
            "visualization_paths": visualization_paths
        }
        
        # Save report to JSON
        report_path = os.path.join(BENCHMARK_OUTPUT_DIR, 'benchmark_report.json')
        with open(report_path, 'w') as f:
            json.dump(report, f, indent=2, default=str)
        
        print(f"\nBenchmark report generated at: {report_path}")
        print(f"Visualizations saved to: {BENCHMARK_OUTPUT_DIR}")
        
        # Assert report was created
        assert os.path.exists(report_path), "Benchmark report was not created"
