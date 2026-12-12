"""Weather states and the default transition matrix, in percent.
Row = today, column = tomorrow (same order as NAMES). Each row sums to 100."""

from components.icons import icon

NAMES = ["Sunny", "Cloudy", "Rainy"]
COL = ["#FCD34D", "#CBD5E1", "#60C5FA"]
ICON = [icon(n, c) for n, c in zip(["sun", "cloud", "rain"], COL)]
DEFAULT = [[70, 20, 10],
           [30, 45, 25],
           [20, 35, 45]]
