"""Research matching hints and explicit identity quarantine; not verified token catalysts."""

UA="CMC100-Free-Open-Intelligence/1.0 public research"
STOP=set("""about after again ahead also among been before being bitcoin blockchain breaking
could crypto cryptocurrency cryptocurrencies despite during finally first from have
inside into latest market markets more news over price prices since their there these
those through today under update updated when where which while will with would
world year years says said token tokens coin coins just next says what yesterday
news new crypto funds data research analysis report reports this that they them
than only some seen much make made main still more last current change""".split())
if __package__ == 'src.intelligence':
    from ..source_config.identity import QNT_ID, DENY_EXCHANGE, SOURCE_PROJECT_CONTEXT
else:
    from source_config.identity import QNT_ID, DENY_EXCHANGE, SOURCE_PROJECT_CONTEXT

