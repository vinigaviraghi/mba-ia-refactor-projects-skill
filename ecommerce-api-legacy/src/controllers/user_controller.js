class UserController {
    constructor(repository) { this.repository = repository; }
    remove = async (req, res, next) => {
        try {
            const result = await this.repository.deleteUser(req.params.id);
            if (!result.changes) return res.status(404).send('Usuário não encontrado');
            return res.send('Usuário deletado com sucesso.');
        } catch (error) { return next(error); }
    };
}
module.exports = UserController;
