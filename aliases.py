

class Aliases:
  aliases = {}

  @staticmethod
  def append_alias(alias_name: str, generator, source: str = None):
    if not alias_name:
      return
    if alias_name not in Aliases.aliases:
      Aliases.aliases[alias_name] = []
      
    Aliases.aliases[alias_name].append(generator)

  @staticmethod
  def get_alias(alias_name: str):
    if alias_name not in Aliases.aliases or len(Aliases.aliases[alias_name]) == 0:
      return None
    return Aliases.aliases[alias_name].pop()
  

  def has_alias(alias_name: str) -> bool:
    return alias_name and alias_name in Aliases.aliases and len(Aliases.aliases[alias_name]) > 0