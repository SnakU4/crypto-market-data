"""Original adjacent source configuration; source IDs and values retained verbatim."""

# Open registry: these are INITIAL SEARCH DIRECTIONS, not a taxonomy of all relevant signals.
THEMES={
 'AI_COMPUTE':('AI agents GPU cloud inference decentralized compute','AI agents inference GPU datacenter infrastructure'),
 'SEMICONDUCTORS':('semiconductor NVIDIA AMD chip supply export restriction','semiconductor foundry AI accelerator supply'),
 'QUANTUM_SECURITY':('quantum computing encryption cryptography post quantum','post quantum cryptography blockchain quantum security'),
 'CYBER_SECURITY':('cybersecurity exploit zero day software supply chain','security vulnerability hack zero day crypto infrastructure'),
 'PAYMENTS':('stablecoin payments merchants cross border settlement','digital payments stablecoin adoption regulation'),
 'TOKENIZATION':('tokenization real world assets bonds settlement','tokenized securities banks custody institutional blockchain'),
 'ENERGY_MINING':('electricity grid datacenters bitcoin mining power','bitcoin miner grid energy AI datacenters'),
 'PRIVACY_ZK':('zero knowledge privacy proof cryptography','ZK cryptography zero knowledge new applications'),
 'AUTONOMOUS_AGENTS':('AI agents digital identity micropayments autonomous','machine to machine payments agents identity'),
 'GAMING_CONSUMERS':('gaming virtual worlds web3 infrastructure adoption','gaming blockchain decentralized user adoption'),
 'MACRO_LIQUIDITY':('dollar yields risk appetite central bank liquidity','interest rates dollar global liquidity risk assets'),
 'REGULATION':('cryptocurrency securities law custody compliance legislation','digital assets court SEC CFTC policy'),
 'EXCHANGE_INFRA':('exchange trading outage crypto custody infrastructure','crypto exchange downtime market structure liquidity'),
 'DEVELOPER_NETWORKS':('developer open source decentralized network protocol','open source protocol vulnerability distributed systems'),
 'ETF_INSTITUTIONAL':('bitcoin ethereum crypto ETF flows institutional','crypto ETF approval redemption institutional allocation'),
 'BIO_IDENTITY':('digital identity privacy biometrics proof of personhood','digital identity decentralized authentication privacy'),
}
# Not a deterministic coin -> theme mapping. Themes are hypotheses needing review.
THEME_WORDS={
 'AI_COMPUTE':r'\b(ai|artificial intelligence|gpu|inference|language model|compute|datacenter|data center)\b',
 'SEMICONDUCTORS':r'\b(semiconductor|chipmaking|foundry|nvidia|amd|semiconductors?|chip supply)\b',
 'QUANTUM_SECURITY':r'\b(quantum|post.quantum|cryptography|lattice.based|encryption)\b',
 'CYBER_SECURITY':r'\b(cyber|exploit|zero.day|vulnerability|hack|breach|malware|security flaw)\b',
 'PAYMENTS':r'\b(payments?|remittance|settlement|stablecoin|cross.border|merchant)\b',
 'TOKENIZATION':r'\b(tokeniz|real.world.asset|rwa|tokenized bond|custody)\b',
 'ENERGY_MINING':r'\b(energy|electricity|power grid|mining|renewable|datacenter power)\b',
 'PRIVACY_ZK':r'\b(zero.knowledge|zk.rollup|privacy|zkp|proof system)\b',
 'AUTONOMOUS_AGENTS':r'\b(ai agents?|autonomous agents?|machine.to.machine|agentic)\b',
 'GAMING_CONSUMERS':r'\b(gaming|gamers|virtual worlds|metaverse|consumer adoption)\b',
 'MACRO_LIQUIDITY':r'\b(inflation|treasury yields?|interest rates?|federal reserve|liquidity|usd|dollar)\b',
 'REGULATION':r'\b(regulation|regulator|court|sec|cftc|legislation|compliance)\b',
 'EXCHANGE_INFRA':r'\b(exchange|outage|latency|custody|market maker|liquidation)\b',
 'DEVELOPER_NETWORKS':r'\b(github|open.source|developer|release|distributed system|consensus)\b',
 'ETF_INSTITUTIONAL':r'\b(etf|institutional|asset manager|blackrock|fund flow)\b',
 'BIO_IDENTITY':r'\b(biometric|identity|proof of personhood|authentication)\b',
}
# Source endpoints only; no brittle unauthorized social-media scraping.
STATIC_FEEDS=[
 ('arxiv_ai','ARXIV','https://rss.arxiv.org/rss/cs.AI'),
 ('arxiv_crypto','ARXIV','https://rss.arxiv.org/rss/cs.CR'),
 ('arxiv_distributed','ARXIV','https://rss.arxiv.org/rss/cs.DC'),
 ('arxiv_ml','ARXIV','https://rss.arxiv.org/rss/cs.LG'),
 ('arxiv_quantum','ARXIV','https://rss.arxiv.org/rss/quant-ph'),
 ('arxiv_econ','ARXIV','https://rss.arxiv.org/rss/econ.GN'),
 ('techcrunch','TECH_NEWS','https://techcrunch.com/feed/'),
 ('ars_technica','TECH_NEWS','https://feeds.arstechnica.com/arstechnica/index'),
 ('mit_tech_review','TECH_NEWS','https://www.technologyreview.com/feed/'),
 ('cloudflare_blog','INFRASTRUCTURE','https://blog.cloudflare.com/rss/'),
 ('cncf_blog','INFRASTRUCTURE','https://www.cncf.io/feed/'),
 ('huggingface_blog','AI_RESEARCH','https://huggingface.co/blog/feed.xml'),
]
# Selected primary-source project release feeds across crypto, security and AI infrastructure.
# NOT an exhaustive mapping of projects to CMC100 tokens. Repo identity is retained.
GITHUB_RELEASE_REPOS=[
 'bitcoin/bitcoin','ethereum/go-ethereum','paradigmxyz/reth',
 'zcash/zcash','lightningnetwork/lnd','libp2p/go-libp2p',
 'pytorch/pytorch','huggingface/transformers','vllm-project/vllm',
 'NVIDIA/TensorRT-LLM','microsoft/quantum','hashicorp/vault',
]
STOPWORDS=set('the this that from with because about their after before into over under when where have more than new how not will may first ever across crypto blockchain bitcoin ethereum technology research open source using people company companies network systems large latest today tomorrow years government model models report news startup users token tokens future fund data world and for now all most some show study could should has had was were are its you your they our there they them being also'.split())


