import json
import datetime
import matplotlib.pyplot as plt
from pathlib import Path
import threading
from typing import Dict, List, Any
import numpy as np

class GameStatistics:
    def __init__(self):
        self.stats_file = "game_statistics.json"
        self.lock = threading.Lock()
        self._load_statistics()
    
    def _load_statistics(self):
        """Load statistics from JSON file or create new if not exists"""
        try:
            with open(self.stats_file, 'r') as f:
                self.statistics = json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            self.statistics = {
                "games": {
                    "Nim": {"wins": 0, "losses": 0, "draws": 0, "high_score": 0, "total_moves": 0, "avg_move_time": 0},
                    "Mancala": {"wins": 0, "losses": 0, "draws": 0, "high_score": 0, "total_moves": 0, "avg_move_time": 0},
                    "Dots and Boxes": {"wins": 0, "losses": 0, "draws": 0, "high_score": 0, "total_moves": 0, "avg_move_time": 0},
                    "Connect Four": {"wins": 0, "losses": 0, "draws": 0, "high_score": 0, "total_moves": 0, "avg_move_time": 0},
                    "Battleship": {"wins": 0, "losses": 0, "draws": 0, "high_score": 0, "total_moves": 0, "avg_move_time": 0}
                },
                "player_progress": [],
                "achievements": {},
                "game_history": []
            }
            self._save_statistics()

    def _save_statistics(self):
        """Save statistics to JSON file with thread safety"""
        with self.lock:
            with open(self.stats_file, 'w') as f:
                json.dump(self.statistics, f, indent=4)

    def record_game_result(self, game_name: str, result: str, score: int, moves: int, move_time: float):
        """Record the result of a game"""
        with self.lock:
            game_stats = self.statistics["games"][game_name]
            
            if result == "win":
                game_stats["wins"] += 1
            elif result == "loss":
                game_stats["losses"] += 1
            else:
                game_stats["draws"] += 1

            if score > game_stats["high_score"]:
                game_stats["high_score"] = score

            game_stats["total_moves"] += moves
            
            # Update average move time
            current_total = game_stats["avg_move_time"] * (game_stats["wins"] + game_stats["losses"] + game_stats["draws"] - 1)
            game_stats["avg_move_time"] = (current_total + move_time) / (game_stats["wins"] + game_stats["losses"] + game_stats["draws"])

            # Record in game history
            self.statistics["game_history"].append({
                "game": game_name,
                "result": result,
                "score": score,
                "moves": moves,
                "timestamp": datetime.datetime.now().isoformat(),
                "move_time": move_time
            })

            self._save_statistics()

    def get_win_rate(self, game_name: str) -> float:
        """Calculate win rate for a specific game"""
        game_stats = self.statistics["games"][game_name]
        total_games = game_stats["wins"] + game_stats["losses"] + game_stats["draws"]
        return (game_stats["wins"] / total_games * 100) if total_games > 0 else 0

    def get_performance_trend(self, game_name: str, last_n_games: int = 10) -> List[Dict[str, Any]]:
        """Get performance trend for the last N games"""
        game_history = [g for g in self.statistics["game_history"] if g["game"] == game_name]
        return game_history[-last_n_games:]

    def generate_performance_report(self, game_name: str = None) -> Dict[str, Any]:
        """Generate a comprehensive performance report"""
        report = {
            "overall_stats": {},
            "recent_performance": {},
            "achievements": self.statistics["achievements"]
        }

        if game_name:
            games_to_analyze = [game_name]
        else:
            games_to_analyze = self.statistics["games"].keys()

        for game in games_to_analyze:
            game_stats = self.statistics["games"][game]
            total_games = game_stats["wins"] + game_stats["losses"] + game_stats["draws"]
            
            report["overall_stats"][game] = {
                "total_games": total_games,
                "win_rate": self.get_win_rate(game),
                "high_score": game_stats["high_score"],
                "avg_moves_per_game": game_stats["total_moves"] / total_games if total_games > 0 else 0,
                "avg_move_time": game_stats["avg_move_time"]
            }

            recent_games = self.get_performance_trend(game, 5)
            report["recent_performance"][game] = recent_games

        return report

    def plot_performance_graphs(self, game_name: str = None):
        """Generate and save performance visualization graphs"""
        if game_name:
            games_to_plot = [game_name]
        else:
            games_to_plot = self.statistics["games"].keys()

        for game in games_to_plot:
            # Win rate over time
            game_history = [g for g in self.statistics["game_history"] if g["game"] == game]
            wins = np.cumsum([1 if g["result"] == "win" else 0 for g in game_history])
            total = np.arange(1, len(game_history) + 1)
            win_rates = wins / total * 100

            plt.figure(figsize=(10, 6))
            plt.plot(win_rates, label='Win Rate %')
            plt.title(f'{game} - Win Rate Over Time')
            plt.xlabel('Games Played')
            plt.ylabel('Win Rate (%)')
            plt.legend()
            plt.grid(True)
            plt.savefig(f'{game.lower().replace(" ", "_")}_win_rate.png')
            plt.close()

            # Score distribution
            scores = [g["score"] for g in game_history]
            plt.figure(figsize=(10, 6))
            plt.hist(scores, bins=20, edgecolor='black')
            plt.title(f'{game} - Score Distribution')
            plt.xlabel('Score')
            plt.ylabel('Frequency')
            plt.grid(True)
            plt.savefig(f'{game.lower().replace(" ", "_")}_score_dist.png')
            plt.close()

    def check_achievements(self, game_name: str, result: str, score: int) -> List[str]:
        """Check and update achievements"""
        new_achievements = []
        game_stats = self.statistics["games"][game_name]
        total_games = game_stats["wins"] + game_stats["losses"] + game_stats["draws"]

        achievement_conditions = {
            f"First {game_name} Win": lambda: result == "win" and game_stats["wins"] == 1,
            f"{game_name} Master": lambda: self.get_win_rate(game_name) >= 70 and total_games >= 20,
            f"{game_name} High Scorer": lambda: score >= game_stats["high_score"] and score > 0,
            f"{game_name} Veteran": lambda: total_games >= 50,
        }

        for achievement, condition in achievement_conditions.items():
            if condition() and achievement not in self.statistics["achievements"]:
                self.statistics["achievements"][achievement] = {
                    "earned_date": datetime.datetime.now().isoformat(),
                    "game": game_name
                }
                new_achievements.append(achievement)

        if new_achievements:
            self._save_statistics()

        return new_achievements

    def get_game_suggestions(self) -> List[str]:
        """Suggest games based on player performance and experience"""
        suggestions = []
        for game, stats in self.statistics["games"].items():
            total_games = stats["wins"] + stats["losses"] + stats["draws"]
            
            # Suggest games with few plays
            if total_games < 5:
                suggestions.append(f"Try playing more {game} to improve your skills!")
            
            # Suggest practice for low win rates
            win_rate = self.get_win_rate(game)
            if total_games >= 5 and win_rate < 40:
                suggestions.append(f"Practice {game} more to improve your win rate of {win_rate:.1f}%")
            
            # Suggest challenging yourself in games you're good at
            if win_rate > 80 and total_games >= 10:
                suggestions.append(f"You're doing great at {game}! Try increasing the difficulty!")

        return suggestions 