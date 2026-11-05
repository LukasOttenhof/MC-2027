# unprompted

Claude Code [skills](https://docs.anthropic.com/en/docs/claude-code/skills) for security research and vulnerability disclosure.

## Skills

### attribute

Attribute leaked environment data to victim organizations by analyzing ownership signals. Useful for analyzing breach data, supply chain attack artifacts, or exfiltrated environment snapshots.

### security-contact

Find verified security contact points for responsible vulnerability disclosure. Checks security.txt, bug bounty databases, and trust centers.

## Installation

Clone the repository and open it in Claude Code:

```
git clone https://github.com/ramimac/unprompted.git
cd unprompted
claude
```

## Usage

```
/attribute <target-directory>
/security-contact <company_name_or_domain>
```

## License

MIT
