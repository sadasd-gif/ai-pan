package net.xdclass.aipan.miniapp.network

import net.xdclass.aipan.miniapp.data.model.*
import okhttp3.MultipartBody
import okhttp3.RequestBody
import retrofit2.Response
import retrofit2.http.*

/**
 * API接口定义
 */
interface ApiService {

    // ============ 认证接口 ============
    
    @POST("/api/account/v1/register")
    suspend fun register(@Body request: RegisterRequest): Response<ApiResponse<Unit>>

    @POST("/api/account/v1/login")
    suspend fun login(@Body request: LoginRequest): Response<ApiResponse<LoginResponse>>

    // ============ 文件管理接口 ============
    
    @GET("/api/file/v1/list")
    suspend fun getFileList(
        @Query("parent_id") parentId: Long
    ): Response<ApiResponse<List<FileItem>>>

    @POST("/api/file/v1/create_folder")
    suspend fun createFolder(@Body request: CreateFolderRequest): Response<ApiResponse<Unit>>

    @POST("/api/file/v1/rename_file")
    suspend fun renameFile(@Body request: RenameFileRequest): Response<ApiResponse<Unit>>

    @GET("/api/file/v1/folder/tree")
    suspend fun getFolderTree(): Response<ApiResponse<List<FolderTreeNode>>>

    @Multipart
    @POST("/api/file/v1/upload")
    suspend fun uploadFile(
        @Part("parentId") parentId: RequestBody,
        @Part("filename") filename: RequestBody,
        @Part("fileMd5") fileMd5: RequestBody,
        @Part("totalSize") totalSize: RequestBody,
        @Part file: MultipartBody.Part
    ): Response<ApiResponse<Unit>>

    @POST("/api/file/v1/second_upload")
    suspend fun secondUpload(@Body request: SecondUploadRequest): Response<ApiResponse<Boolean>>

    @POST("/api/file/v1/move_batch")
    suspend fun moveFiles(@Body request: BatchFileRequest): Response<ApiResponse<Unit>>

    @POST("/api/file/v1/del_batch")
    suspend fun deleteFiles(@Body request: BatchFileRequest): Response<ApiResponse<Unit>>

    @POST("/api/file/v1/copy_batch")
    suspend fun copyFiles(@Body request: BatchFileRequest): Response<ApiResponse<Unit>>

    // ============ 分片上传接口 ============
    
    @POST("/api/file/v1/init_file_chunk_task")
    suspend fun initChunkUpload(@Body request: ChunkInitRequest): Response<ApiResponse<ChunkUploadInfo>>

    @GET("/api/file/v1/get_file_chunk_upload_url/{identifier}/{partNumber}")
    suspend fun getChunkUploadUrl(
        @Path("identifier") identifier: String,
        @Path("partNumber") partNumber: Int
    ): Response<ApiResponse<String>>

    @POST("/api/file/v1/merge_file_chunk")
    suspend fun mergeChunks(@Body request: MergeChunkRequest): Response<ApiResponse<Unit>>

    @GET("/api/file/v1/chunk_upload_progress/{identifier}")
    suspend fun getUploadProgress(
        @Path("identifier") identifier: String
    ): Response<ApiResponse<ChunkUploadInfo>>

    // ============ 回收站接口 ============
    
    @GET("/api/recycle/v1/list")
    suspend fun getRecycleList(): Response<ApiResponse<List<FileItem>>>

    @POST("/api/recycle/v1/restore")
    suspend fun restoreFiles(@Body request: BatchFileRequest): Response<ApiResponse<Unit>>

    @POST("/api/recycle/v1/delete")
    suspend fun permanentDeleteFiles(@Body request: BatchFileRequest): Response<ApiResponse<Unit>>

    // ============ 分享接口 ============
    
    @GET("/api/share/v1/list")
    suspend fun getShareList(): Response<ApiResponse<List<ShareItem>>>

    @POST("/api/share/v1/create")
    suspend fun createShare(@Body request: CreateShareRequest): Response<ApiResponse<ShareDetail>>

    @POST("/api/share/v1/check")
    suspend fun checkShare(@Body request: CheckShareRequest): Response<ApiResponse<ShareDetail>>

    @POST("/api/share/v1/cancel")
    suspend fun cancelShare(@Body request: CancelShareRequest): Response<ApiResponse<Unit>>

    // ============ AI功能接口 ============
    
    @POST("/api/ai/v1/classify")
    suspend fun classifyFile(@Body request: ClassifyRequest): Response<ApiResponse<ClassifyResult>>

    @GET("/api/ai/v1/classifications")
    suspend fun getClassifications(): Response<ApiResponse<List<FileClassification>>>

    @POST("/api/ai/v1/auto-process")
    suspend fun autoProcess(@Body request: AutoProcessRequest): Response<ApiResponse<Unit>>

    @GET("/api/ai/v1/search")
    suspend fun searchFiles(
        @Query("query") query: String,
        @Query("limit") limit: Int = 20
    ): Response<ApiResponse<List<FileItem>>>

    // ============ Agent接口 ============
    
    @POST("/api/agent/v1/chat")
    suspend fun chatWithAgent(@Body request: AgentChatRequest): Response<ApiResponse<AgentChatResponse>>

    @GET("/api/agent/v1/history")
    suspend fun getAgentHistory(
        @Query("limit") limit: Int = 50
    ): Response<ApiResponse<List<AgentMessage>>>
}