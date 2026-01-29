"""
Centralized color palette for the IDE.

This module contains all color constants used throughout the application.
Changing colors here will update them across the entire UI.
"""


class Colors:
    """Central color definitions for the IDE theme."""
    
    # Background colors
    BACKGROUND_DARKEST = "#1b1f24"   # Darkest background (pressed states)
    BACKGROUND_DARK = "#1e222a"      # Dark borders, separators
    BACKGROUND_MAIN = "#23272b"      # Primary background
    BACKGROUND_LIGHT = "#2d323b"     # Lighter background (hover states)
    BACKGROUND_HOVER = "#31363f"     # Tree view hover
    
    # Primary theme colors
    PRIMARY = "#344955"              # Main theme color
    PRIMARY_HOVER = "#3a5060"        # Primary hover state
    
    # Accent colors
    ACCENT = "#78A083"               # Primary accent (green)
    ACCENT_LIGHT = "#8fb59a"         # Lighter accent (hover)
    ACCENT_DARK = "#6a8f77"          # Darker accent (pressed)
    ACCENT_MUTED = "#5f7f6a"         # Muted accent (disabled)
    ACCENT_BRIGHT = "#aee9d1"        # Bright accent (highlights)
    
    # Text colors
    TEXT_PRIMARY = "#e0e0e0"         # Primary text
    TEXT_SECONDARY = "#a9b4c0"       # Secondary/muted text
    TEXT_MUTED = "#8a8f98"           # Disabled text
    TEXT_ACCENT = "#78A083"          # Accent text (same as ACCENT)
    TEXT_BRIGHT = "#ffffff"          # Bright white text
    
    # Border colors
    BORDER_DARK = "#1e222a"          # Dark borders
    BORDER_MAIN = "#2d323b"          # Standard borders
    BORDER_LIGHT = "#3a404a"         # Light borders (focus states)
    BORDER_ACCENT = "#78A083"        # Accent colored borders
    BORDER_TAB = "#5a6577"           # Tab borders
    
    # Status colors
    ERROR = "#e57373"                # Error/danger red
    ERROR_HOVER = "#ef9a9a"          # Error hover state
    WARNING = "#ffb74d"              # Warning orange
    SUCCESS = "#81c784"              # Success green
    INFO = "#64b5f6"                 # Info blue
    
    # Tab colors
    TAB_SELECTED_BG = "#4a5568"      # Selected tab background
    TAB_UNSELECTED_BG = "#31395a"    # Unselected tab background
    TAB_SELECTED_BORDER = "#78A083"  # Selected tab border
    TAB_UNSELECTED_BORDER = "#5a6577"  # Unselected tab border
    TAB_LABEL_SELECTED = "#ffffff"   # Selected tab text
    TAB_LABEL_UNSELECTED = "#a0aec0" # Unselected tab text


# Convenience function to get colors as hex strings
def get_color(name: str) -> str:
    """Get a color value by name."""
    return getattr(Colors, name.upper(), Colors.TEXT_PRIMARY)
