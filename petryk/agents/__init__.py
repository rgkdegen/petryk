from .base import Agent, Signal
from .head import WhaleRadar, XSentiment, ChartVision, RugSniff, VolumeFlow
from .body import RiskGate, SniperBuy, Execution, ExitTPSL, StopGuard

ANATOMY = {
    "ear_b":  WhaleRadar("ear_b", "WHALE RADAR", 1.0),
    "ear_f":  XSentiment("ear_f", "X SENTIMENT", 0.8),
    "eye":    ChartVision("eye", "CHART VISION", 1.4),
    "nose":   RugSniff("nose", "RUG SNIFF", 1.0),
    "whisk":  VolumeFlow("whisk", "VOLUME FLOW", 1.2),
    "chest":  RiskGate("chest", "RISK GATE"),
    "paw":    SniperBuy("paw", "SNIPER · BUY"),
    "haunch": Execution("haunch", "EXECUTION"),
    "foot":   ExitTPSL("foot", "EXIT · TP/SL"),
    "tail":   StopGuard("tail", "STOP GUARD"),
}
SENSES = ["ear_b", "ear_f", "nose", "whisk", "eye"]
