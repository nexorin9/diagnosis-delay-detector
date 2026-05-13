"""Data formatting utilities for visualization."""

from typing import Any, Dict, List, Optional


class DataFormatter:
    """Formats data for chart consumption."""

    @staticmethod
    def format_for_pie(data: Dict[str, int]) -> List[Dict[str, Any]]:
        """Format dictionary data for pie chart.

        Args:
            data: Dictionary of label -> value

        Returns:
            List of {name, value} dicts
        """
        return [
            {"name": label, "value": value}
            for label, value in data.items()
        ]

    @staticmethod
    def format_for_bar(data: Dict[str, int], color: str = "#667eea") -> List[Dict[str, Any]]:
        """Format dictionary data for bar chart.

        Args:
            data: Dictionary of label -> value
            color: Bar color

        Returns:
            List of {value, itemStyle: {color}} dicts
        """
        return [
            {"value": value, "itemStyle": {"color": color}}
            for value in data.values()
        ]

    @staticmethod
    def format_for_line(data: Dict[str, int], color: str = "#667eea") -> List[Dict[str, Any]]:
        """Format dictionary data for line chart.

        Args:
            data: Dictionary of label -> value
            color: Line color

        Returns:
            List of {value, itemStyle: {color}} dicts
        """
        return [
            {"value": value, "itemStyle": {"color": color}}
            for value in data.values()
        ]

    @staticmethod
    def get_x_axis(data: Dict[str, int]) -> List[str]:
        """Get x-axis labels from dictionary.

        Args:
            data: Dictionary of label -> value

        Returns:
            List of labels
        """
        return list(data.keys())

    @staticmethod
    def sort_by_value(
        data: Dict[str, int],
        descending: bool = True
    ) -> Dict[str, int]:
        """Sort dictionary by values.

        Args:
            data: Dictionary to sort
            descending: Sort in descending order

        Returns:
            Sorted dictionary
        """
        return dict(sorted(
            data.items(),
            key=lambda x: x[1],
            reverse=descending
        ))

    @staticmethod
    def top_n(data: Dict[str, int], n: int = 10) -> Dict[str, int]:
        """Get top N items from dictionary.

        Args:
            data: Dictionary to filter
            n: Number of top items

        Returns:
            Dictionary with top N items
        """
        sorted_data = DataFormatter.sort_by_value(data)
        return dict(list(sorted_data.items())[:n])
