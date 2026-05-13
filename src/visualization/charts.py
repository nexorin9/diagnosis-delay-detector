"""Chart generation utilities using ECharts."""

from typing import Any, Dict, List


class ChartGenerator:
    """Generates ECharts chart configurations."""

    @staticmethod
    def generate_pie_chart(
        title: str,
        data: List[Dict[str, Any]],
        colors: List[str] = None
    ) -> Dict[str, Any]:
        """Generate a pie chart configuration.

        Args:
            title: Chart title
            data: List of {name, value} dicts
            colors: Optional color list

        Returns:
            ECharts configuration dict
        """
        config = {
            "title": {
                "text": title,
                "left": "center",
                "textStyle": {
                    "fontSize": 14,
                    "fontWeight": "normal",
                }
            },
            "tooltip": {
                "trigger": "item",
                "formatter": "{b}: {c} ({d}%)"
            },
            "series": [{
                "type": "pie",
                "radius": ["40%", "70%"],
                "avoidLabelOverlap": False,
                "itemStyle": {
                    "borderRadius": 10,
                    "borderColor": "#fff",
                    "borderWidth": 2
                },
                "label": {
                    "show": True,
                    "formatter": "{b}: {c}"
                },
                "data": data
            }]
        }

        if colors:
            config["color"] = colors

        return config

    @staticmethod
    def generate_bar_chart(
        title: str,
        x_data: List[str],
        y_data: List[Dict[str, Any]],
        colors: List[str] = None
    ) -> Dict[str, Any]:
        """Generate a bar chart configuration.

        Args:
            title: Chart title
            x_data: X-axis data
            y_data: List of {value, itemStyle: {color}} dicts
            colors: Optional color list

        Returns:
            ECharts configuration dict
        """
        config = {
            "title": {
                "text": title,
                "left": "center",
                "textStyle": {
                    "fontSize": 14,
                    "fontWeight": "normal",
                }
            },
            "tooltip": {
                "trigger": "axis",
                "axisPointer": {
                    "type": "shadow"
                }
            },
            "grid": {
                "left": "3%",
                "right": "4%",
                "bottom": "3%",
                "containLabel": True
            },
            "xAxis": {
                "type": "category",
                "data": x_data,
                "axisLabel": {
                    "rotate": 45 if len(x_data) > 6 else 0
                }
            },
            "yAxis": {
                "type": "value"
            },
            "series": [{
                "type": "bar",
                "data": y_data,
                "barWidth": "50%",
                "itemStyle": {
                    "borderRadius": [5, 5, 0, 0]
                }
            }]
        }

        if colors:
            config["color"] = colors

        return config

    @staticmethod
    def generate_line_chart(
        title: str,
        x_data: List[str],
        y_data: List[Dict[str, Any]],
        colors: List[str] = None
    ) -> Dict[str, Any]:
        """Generate a line chart configuration.

        Args:
            title: Chart title
            x_data: X-axis data (time periods)
            y_data: List of {value, itemStyle: {color}} dicts
            colors: Optional color list

        Returns:
            ECharts configuration dict
        """
        config = {
            "title": {
                "text": title,
                "left": "center",
                "textStyle": {
                    "fontSize": 14,
                    "fontWeight": "normal",
                }
            },
            "tooltip": {
                "trigger": "axis"
            },
            "grid": {
                "left": "3%",
                "right": "4%",
                "bottom": "3%",
                "containLabel": True
            },
            "xAxis": {
                "type": "category",
                "data": x_data,
                "boundaryGap": False,
                "axisLabel": {
                    "rotate": 45 if len(x_data) > 6 else 0
                }
            },
            "yAxis": {
                "type": "value"
            },
            "series": [{
                "type": "line",
                "data": y_data,
                "smooth": True,
                "itemStyle": {
                    "borderRadius": [5, 5, 0, 0]
                },
                "areaStyle": {
                    "opacity": 0.3
                }
            }]
        }

        if colors:
            config["color"] = colors

        return config

    @staticmethod
    def generate_gauge_chart(
        title: str,
        value: float,
        max_value: float = 100,
        colors: List[str] = None
    ) -> Dict[str, Any]:
        """Generate a gauge chart configuration.

        Args:
            title: Chart title
            value: Current value
            max_value: Maximum value
            colors: Optional color list

        Returns:
            ECharts configuration dict
        """
        config = {
            "title": {
                "text": title,
                "left": "center",
                "textStyle": {
                    "fontSize": 14,
                    "fontWeight": "normal",
                }
            },
            "series": [{
                "type": "gauge",
                "startAngle": 180,
                "endAngle": 0,
                "min": 0,
                "max": max_value,
                "splitNumber": 10,
                "itemStyle": {
                    "borderRadius": 5
                },
                "data": [{
                    "value": value,
                    "name": ""
                }],
                "axisLine": {
                    "lineStyle": {
                        "width": 6,
                        "color": [
                            [0.3, "#52c41a"],
                            [0.7, "#faad14"],
                            [1, "#f5222d"]
                        ]
                    }
                },
                "splitLine": {
                    "length": 10,
                    "lineStyle": {
                        "width": 2
                    }
                },
                "axisTick": {
                    "length": 5
                },
                "axisLabel": {
                    "distance": 15
                },
                "pointer": {
                    "width": 5
                },
                "detail": {
                    "formatter": "{value}%",
                    "fontSize": 20
                }
            }]
        }

        if colors:
            config["color"] = colors

        return config
