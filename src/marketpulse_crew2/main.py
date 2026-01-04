"""
Main entry point for MarketPulse Crew 2

Usage:
    python -m marketpulse_crew2.main --competitor Samsung
    python -m marketpulse_crew2.main --competitor Samsung --prior-data crew1.json --verbose
"""

import argparse
import json
import logging
import os
import sys
from pathlib import Path
from datetime import datetime

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler('logs/crew2_debug.log', mode='a')
    ]
)
logger = logging.getLogger(__name__)

# Ensure logs directory exists
os.makedirs('logs', exist_ok=True)
os.makedirs('outputs', exist_ok=True)


def load_prior_data(prior_data_path: str) -> dict:
    """Load prior crew data if provided."""
    if not prior_data_path:
        return {}
    
    if not os.path.exists(prior_data_path):
        logger.warning(f"Prior data file not found: {prior_data_path}")
        return {}
    
    try:
        with open(prior_data_path, 'r') as f:
            data = json.load(f)
        logger.info(f"Loaded prior data from {prior_data_path}")
        return data
    except json.JSONDecodeError as e:
        logger.error(f"Invalid JSON in prior data: {e}")
        return {}
    except Exception as e:
        logger.error(f"Error loading prior data: {e}")
        return {}


def save_output(output_data: dict, output_path: str) -> None:
    """Save crew output to JSON file."""
    try:
        # Ensure output directory exists
        os.makedirs(os.path.dirname(output_path) if os.path.dirname(output_path) else 'outputs', exist_ok=True)
        
        with open(output_path, 'w') as f:
            json.dump(output_data, f, indent=2)
        logger.info(f"Output saved to {output_path}")
        print(f"\n✅ Output saved to: {output_path}")
    except Exception as e:
        logger.error(f"Error saving output: {e}")
        raise


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description='MarketPulse Crew 2: Real-Time Customer Intelligence',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python -m marketpulse_crew2.main --competitor Samsung
  python -m marketpulse_crew2.main --competitor Samsung --prior-data crew1.json --verbose
  python -m marketpulse_crew2.main --competitor Apple --output my_intel.json
        """
    )
    
    parser.add_argument(
        '--competitor',
        type=str,
        required=True,
        help='Competitor company name (e.g., Samsung, Apple, Google)'
    )
    
    parser.add_argument(
        '--prior-data',
        type=str,
        default=None,
        help='Path to prior crew data (JSON) from Crew 1 for merging'
    )
    
    parser.add_argument(
        '--output',
        type=str,
        default='outputs/customer_intel.json',
        help='Output file path (default: outputs/customer_intel.json)'
    )
    
    parser.add_argument(
        '--verbose',
        action='store_true',
        help='Enable verbose logging'
    )
    
    parser.add_argument(
        '--timeout',
        type=int,
        default=300,
        help='Crew execution timeout in seconds (default: 300)'
    )
    
    args = parser.parse_args()
    
    # Update logging level if verbose
    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)
        logger.debug("Verbose mode enabled")
    
    logger.info(f"Starting MarketPulse Crew 2 for competitor: {args.competitor}")
    
    try:
        # Import crew here to avoid immediate dependency issues
        from .crew import MarketPulseCrew2
        
        # Load prior data
        prior_data = load_prior_data(args.prior_data)
        
        # Initialize crew
        logger.info("Initializing MarketPulse Crew 2...")
        crew = MarketPulseCrew2()
        
        # Prepare inputs
        inputs = {
            "competitor": args.competitor,
            "prior_data": prior_data
        }
        
        logger.info(f"Kicking off crew with inputs: {inputs}")
        print(f"\n🚀 Starting customer intelligence analysis for: {args.competitor}")
        print(f"⏱️  This may take 45-90 seconds (real-time data fetching)...\n")
        
        # Execute crew
        result = crew.crew().kickoff(inputs=inputs)
        
        # Parse result
        if isinstance(result, str):
            try:
                output_data = json.loads(result)
            except json.JSONDecodeError:
                logger.warning("Could not parse crew output as JSON, wrapping in default structure")
                output_data = {
                    "competitor": args.competitor,
                    "timestamp": datetime.utcnow().isoformat() + "Z",
                    "raw_output": result,
                    "error": "Output parsing failed"
                }
        elif isinstance(result, dict):
            output_data = result
        else:
            output_data = {
                "competitor": args.competitor,
                "timestamp": datetime.utcnow().isoformat() + "Z",
                "raw_output": str(result)
            }
        
        # Ensure required fields
        if "competitor" not in output_data:
            output_data["competitor"] = args.competitor
        if "timestamp" not in output_data:
            output_data["timestamp"] = datetime.utcnow().isoformat() + "Z"
        
        # Save output
        save_output(output_data, args.output)
        
        logger.info("✅ Crew execution completed successfully")
        print(f"✅ Analysis complete! Results saved to: {args.output}\n")
        
        # Print summary
        if "reviews_analyzed" in output_data:
            print(f"📊 Reviews analyzed: {output_data['reviews_analyzed']}")
        if "sources" in output_data:
            print(f"📍 Sources used: {', '.join(output_data['sources'])}")
        if "sentiment_analysis" in output_data and "overall_sentiment_score" in output_data["sentiment_analysis"]:
            score = output_data["sentiment_analysis"]["overall_sentiment_score"]
            print(f"😊 Overall sentiment: {score:.2f} (range: -1 to +1)")
        
        return 0
        
    except ImportError as e:
        logger.error(f"Failed to import crew: {e}")
        print(f"❌ Error: Failed to import MarketPulseCrew2. {e}")
        print("Make sure all dependencies are installed: pip install -e .")
        return 1
    except Exception as e:
        logger.error(f"Crew execution failed: {e}", exc_info=True)
        print(f"❌ Error during crew execution: {e}")
        print("Check logs/crew2_debug.log for detailed error information")
        return 1


if __name__ == "__main__":
    sys.exit(main())
