// Jest runs under CommonJS and has no concept of `import.meta.env` (a Vite/ESM-only
// feature), so this plugin rewrites it to `process.env` just for the test transform.
const importMetaEnvPlugin = () => ({
  visitor: {
    MemberExpression(path) {
      const { object, property } = path.node

      if (
        object.type === 'MetaProperty' &&
        object.meta.name === 'import' &&
        object.property.name === 'meta' &&
        property.name === 'env'
      ) {
        path.replaceWithSourceString('process.env')
      }
    },
  },
})

module.exports = {
  presets: [
    ['@babel/preset-env', { targets: { node: 'current' } }],
    ['@babel/preset-react', { runtime: 'automatic' }],
    '@babel/preset-typescript',
  ],
  plugins: [importMetaEnvPlugin],
}
