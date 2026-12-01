(() => {
  const databaseName = 'babb-reader';
  const databaseVersion = 5;
  const stores = {
    articles: 'path',
    highlights: 'id',
    comments: 'id',
    history: 'path',
    navigation: 'id'
  };

  function open() {
    return new Promise((resolve, reject) => {
      const request = indexedDB.open(databaseName, databaseVersion);
      request.onupgradeneeded = () => {
        const db = request.result;
        for (const [name, keyPath] of Object.entries(stores)) {
          if (!db.objectStoreNames.contains(name)) db.createObjectStore(name, {keyPath});
        }
      };
      request.onsuccess = () => resolve(request.result);
      request.onerror = () => reject(request.error);
    });
  }

  window.BabbReaderStorage = {open};
})();
