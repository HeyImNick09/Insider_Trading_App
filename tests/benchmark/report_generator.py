"""
Benchmark report generator for Insider Trading Application
"""
import os
import json
import pandas as pd
import matplotlib.pyplot as plt
from datetime import datetime
from typing import Dict, Any, List, Optional
from jinja2 import Environment, FileSystemLoader

# Import benchmark components
from data_collection import collect_all_metrics, collect_metrics_by_signal_type, collect_metrics_by_confidence
from visualization import (
    create_radar_chart, create_bar_chart, create_heatmap, 
    create_network_diagram, create_comparison_table, save_visualizations
)
from conftest import COMPETITORS, PERFORMANCE_METRICS

class BenchmarkReportGenerator:
    """Benchmark report generator"""
    
    def __init__(self, output_dir: str):
        """
        Initialize benchmark report generator
        
        Args:
            output_dir: Output directory for benchmark report
        """
        self.output_dir = output_dir
        self.template_dir = os.path.join(os.path.dirname(__file__), 'templates')
        self.env = Environment(loader=FileSystemLoader(self.template_dir))
        
        # Create output directory if it doesn't exist
        os.makedirs(self.output_dir, exist_ok=True)
        os.makedirs(os.path.join(self.output_dir, 'images'), exist_ok=True)
    
    def generate_report(self, 
                       our_metrics: Dict[str, float],
                       metrics_by_type: Dict[str, Dict[str, float]],
                       metrics_by_confidence: Dict[str, Dict[str, float]],
                       historical_signals: pd.DataFrame) -> str:
        """
        Generate benchmark report
        
        Args:
            our_metrics: Our app's metrics
            metrics_by_type: Metrics by signal type
            metrics_by_confidence: Metrics by confidence level
            historical_signals: Historical signals DataFrame
            
        Returns:
            Path to generated report
        """
        # Prepare data for visualizations
        metrics_data = {
            "Insider Trading App": our_metrics
        }
        
        # Add competitor data
        for name, info in COMPETITORS.items():
            # Generate realistic but varied metrics
            metrics_data[name] = {
                "name": name,
                "signal_accuracy": float(info.get("signal_accuracy", 70)),
                "average_return": float(info.get("average_return", 2.5)),
                "signal_latency": float(info.get("signal_latency", 30)),
                "risk_adjusted_return": float(info.get("risk_adjusted_return", 1.5)),
                "max_drawdown": float(info.get("max_drawdown", 15)),
                "win_loss_ratio": float(info.get("win_loss_ratio", 1.5)),
                "api_response_time": float(info.get("api_response_time", 200)),
            }
        
        # Our app features
        our_app_features = {
            "api_available": True,
            "insider_trading": True,
            "risk_management": True
        }
        
        # Save visualizations
        visualization_paths = save_visualizations(
            os.path.join(self.output_dir, 'images'),
            metrics_data,
            PERFORMANCE_METRICS,
            metrics_by_type,
            COMPETITORS,
            our_app_features
        )
        
        # Create comparison table
        comparison_table = create_comparison_table(metrics_data, PERFORMANCE_METRICS)
        
        # Calculate performance by signal type
        performance_by_type = pd.DataFrame.from_dict(
            {k: v for k, v in metrics_by_type.items()},
            orient='index'
        )
        
        # Calculate performance by confidence level
        performance_by_confidence = pd.DataFrame.from_dict(
            {k: v for k, v in metrics_by_confidence.items()},
            orient='index'
        )
        
        # Calculate overall ranking
        ranking = []
        for platform, metrics in metrics_data.items():
            score = 0
            for metric, value in metrics.items():
                if metric != 'name':
                    # Higher is better
                    if PERFORMANCE_METRICS.get(metric, {}).get('higher_is_better', True):
                        score += value / max([m.get(metric, 0.001) for m in metrics_data.values()])
                    # Lower is better
                    else:
                        score += min([m.get(metric, float('inf')) for m in metrics_data.values()]) / max(value, 0.001)
            
            ranking.append({
                'platform': platform,
                'score': score
            })
        
        # Sort ranking by score
        ranking = sorted(ranking, key=lambda x: x['score'], reverse=True)
        
        # Create report data
        report_data = {
            'title': 'Insider Trading Application Benchmark Report',
            'date': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'our_metrics': our_metrics,
            'metrics_data': metrics_data,
            'metrics_info': PERFORMANCE_METRICS,
            'metrics_by_type': metrics_by_type,
            'metrics_by_confidence': metrics_by_confidence,
            'visualization_paths': {k: os.path.relpath(v, self.output_dir) for k, v in visualization_paths.items()},
            'comparison_table': comparison_table.to_html(classes='table table-striped', index=False),
            'performance_by_type': performance_by_type.to_html(classes='table table-striped'),
            'performance_by_confidence': performance_by_confidence.to_html(classes='table table-striped'),
            'ranking': ranking,
            'our_rank': next((i+1 for i, r in enumerate(ranking) if r['platform'] == 'Insider Trading App'), 0)
        }
        
        # Render report template
        template = self.env.get_template('benchmark_report.html')
        report_html = template.render(**report_data)
        
        # Save report
        report_path = os.path.join(self.output_dir, 'benchmark_report.html')
        with open(report_path, 'w') as f:
            f.write(report_html)
        
        # Save report data as JSON
        json_path = os.path.join(self.output_dir, 'benchmark_data.json')
        with open(json_path, 'w') as f:
            json.dump({
                'our_metrics': our_metrics,
                'metrics_by_type': metrics_by_type,
                'metrics_by_confidence': metrics_by_confidence,
                'ranking': ranking,
                'our_rank': report_data['our_rank']
            }, f, indent=2, default=str)
        
        return report_path

def generate_benchmark_report(historical_signals: pd.DataFrame, output_dir: str) -> str:
    """
    Generate benchmark report
    
    Args:
        historical_signals: Historical signals DataFrame
        output_dir: Output directory for benchmark report
        
    Returns:
        Path to generated report
    """
    # Calculate metrics
    our_metrics = collect_all_metrics(historical_signals)
    metrics_by_type = collect_metrics_by_signal_type(historical_signals)
    metrics_by_confidence = collect_metrics_by_confidence(historical_signals)
    
    # Generate report
    generator = BenchmarkReportGenerator(output_dir)
    report_path = generator.generate_report(
        our_metrics,
        metrics_by_type,
        metrics_by_confidence,
        historical_signals
    )
    
    return report_path

if __name__ == '__main__':
    # Example usage
    import sys
    from conftest import historical_signals as get_historical_signals
    
    # Get historical signals
    signals = get_historical_signals()
    
    # Generate report
    output_dir = sys.argv[1] if len(sys.argv) > 1 else 'benchmark_results'
    report_path = generate_benchmark_report(signals, output_dir)
    
    print(f"Benchmark report generated at: {report_path}")
